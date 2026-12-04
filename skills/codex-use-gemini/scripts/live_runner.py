"""One explicitly authorized text-only native attempt. Claims are never replayed."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import time

spec=importlib.util.spec_from_file_location('gemini_text_contract',Path(__file__).with_name('contract.py'))
contract=importlib.util.module_from_spec(spec);spec.loader.exec_module(contract)
POLICY=dict(agentMode='',toolPermission='strict',allowNonWorkspaceAccess=False,useG1Credits=False,
    modelProvider='',disableSlashCommands=True,statusLine=False,title=False,
    permissions=dict(allow=[],ask=[],deny=[name+'(*)' for name in
        ('read_file','write_file','read_url','execute_url','download_url','command','unsandboxed','mcp')]))
ENVIRONMENT_KEYS=frozenset(name.casefold() for name in (
    'SystemRoot','WINDIR','SystemDrive','COMSPEC','PATHEXT','PATH','USERPROFILE','APPDATA','LOCALAPPDATA',
    'TEMP','TMP','HOMEDRIVE','HOMEPATH','USERNAME','USERDOMAIN','HOME','LANG','LC_ALL',
    'HTTP_PROXY','HTTPS_PROXY','NO_PROXY','SSL_CERT_FILE','SSL_CERT_DIR','NODE_EXTRA_CA_CERTS'))


def child_environment(source=None):
    values=os.environ if source is None else source
    result={key:value for key,value in values.items() if key.casefold() in ENVIRONMENT_KEYS}
    result['AGY_CLI_DISABLE_AUTO_UPDATE']='true'
    return result


def configuration_snapshot(home=None):
    """Hash a bounded documented customization surface, not credential stores.

    This detects drift in reviewed metadata; it is not a permission/OS sandbox.
    """
    home=Path.home() if home is None else Path(home);rows=[]
    def identity(stat):return (stat.st_dev,stat.st_ino,stat.st_mode,stat.st_nlink,stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns)
    def fingerprint(path):
        before=path.lstat()
        contract.require(path.is_file() and before.st_nlink==1 and before.st_size<=262144,'configuration_file_budget')
        data=path.read_bytes();after=path.lstat()
        contract.require(identity(before)==identity(after) and len(data)==before.st_size,'configuration_changed_during_snapshot')
        return contract.digest(data)
    for name in ('.agents/AGENTS.md','.agents/GEMINI.md','.gemini/AGENTS.md','.gemini/GEMINI.md',
        '.gemini/config/AGENTS.md','.gemini/config/GEMINI.md','.gemini/config/config.json',
        '.gemini/config/hooks.json','.gemini/config/mcp_config.json','.gemini/antigravity-cli/settings.json'):
        path=home/name
        contract.require(not path.is_symlink(),'configuration_link_unsupported')
        row=[name,path.exists()]
        if path.exists():
            contract.require(not getattr(path.lstat(),'st_file_attributes',0)&0x400,'configuration_link_unsupported')
            row.append(fingerprint(path))
        rows.append(row)
    for name in ('.gemini/config/plugins','.gemini/config/sidecars','.gemini/config/agents',
        '.gemini/config/rules','.gemini/config/skills','.gemini/skills','.gemini/antigravity-cli/skills'):
        path=home/name
        contract.require(not path.is_symlink(),'configuration_link_unsupported')
        manifest=[];stack=[path] if path.exists() else [];count=0;size=0
        if path.exists():
            contract.require(not path.is_symlink() and path.is_dir(),'configuration_directory_type')
        while stack:
            directory=stack.pop()
            contract.require(not directory.is_symlink() and not getattr(directory.lstat(),'st_file_attributes',0)&0x400,
                'configuration_link_unsupported')
            for item in directory.iterdir():
                count+=1;contract.require(count<=256,'configuration_directory_budget')
                before=item.lstat()
                contract.require(not item.is_symlink() and not getattr(before,'st_file_attributes',0)&0x400,'configuration_link_unsupported')
                relative=item.relative_to(home).as_posix()
                if item.is_dir():stack.append(item);manifest.append([relative,'directory'])
                else:
                    name_lower=item.name.casefold()
                    contract.require(item.is_file() and before.st_nlink==1 and before.st_size<=262144,
                        'configuration_file_budget')
                    contract.require(not (name_lower.startswith('.env') or any(word in name_lower for word in
                        ('credential','secret','token')) or name_lower in ('auth.json','auth.db')),
                        'configuration_sensitive_file_unsupported')
                    size+=before.st_size;contract.require(size<=4194304,'configuration_tree_budget')
                    manifest.append([relative,fingerprint(item)])
        rows.append([name,path.exists(),sorted(manifest)])
    return contract.digest(json.dumps(rows,sort_keys=True).encode())


def write_new(path,value):
    with Path(path).open('xb') as stream:
        stream.write((json.dumps(value,sort_keys=True,ensure_ascii=True)+'\n').encode());stream.flush();os.fsync(stream.fileno())
    if os.name!='nt':
        descriptor=os.open(str(Path(path).parent),os.O_RDONLY)
        try:os.fsync(descriptor)
        finally:os.close(descriptor)


def capture_process(argv,stdin,cwd,environment,timeout,stdout_limit,*,kill_owned=False):
    """Bounded concurrent I/O. No process search, shell or automatic second launch.

    Graceful-only is the default: a live child remains uncertain, never killed.
    The optional owned-child termination requires explicit caller authorization.
    """
    flags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    process=subprocess.Popen(argv,cwd=str(cwd),env=environment,shell=False,stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0,creationflags=flags)
    started=time.monotonic();failed=threading.Event();reasons=set();streams={};buffer_lock=threading.Lock();reason_lock=threading.Lock()
    def fail(reason):
        with reason_lock:reasons.add(reason)
        failed.set()
    def drain(name,pipe,limit):
        data=bytearray();pending=bytearray();total=0;events=0
        with buffer_lock:streams[name]=dict(data=data,total=0,closed=False)
        try:
            while True:
                block=os.read(pipe.fileno(),4096)
                if not block:break
                total+=len(block)
                with buffer_lock:
                    data.extend(block[:max(0,limit-len(data))]);streams[name]['total']=total
                if total>limit:fail(name+'_budget')
                if name=='stdout' and not failed.is_set():
                    pending.extend(block)
                    while b'\n' in pending:
                        line,_,remaining=pending.partition(b'\n');pending=bytearray(remaining)
                        if line:
                            events+=1
                            if events>contract.MAX_EVENTS or len(line)>65536:fail('event_budget')
                    if len(pending)>65536:fail('event_budget')
        except (OSError,ValueError):fail(name+'_read_error')
        finally:
            with buffer_lock:streams[name]['closed']=True
    def feed():
        try:
            view=memoryview(stdin)
            while view:
                count=os.write(process.stdin.fileno(),view)
                if count<=0:raise OSError('stdin_unavailable')
                view=view[count:]
        except (OSError,ValueError):pass  # Terminal evidence decides failure; never replay.
        finally:
            try:process.stdin.close()
            except OSError:pass
    readers=[threading.Thread(target=drain,args=(name,pipe,limit),daemon=True)
        for name,pipe,limit in (('stdout',process.stdout,stdout_limit),('stderr',process.stderr,65536))]
    threads=readers+[threading.Thread(target=feed,daemon=True)]
    for thread in threads:thread.start()
    timed_out=False
    while process.poll() is None:
        if time.monotonic()-started>=timeout:timed_out=True;fail('deadline')
        if failed.is_set():
            if kill_owned:
                try:process.kill()
                except OSError:fail('owned_child_termination_unconfirmed')
            break
        failed.wait(.01)
    try:process.wait(timeout=2)
    except subprocess.TimeoutExpired:fail('owned_child_exit_unconfirmed')
    deadline=time.monotonic()+1
    for thread in threads:thread.join(max(0,deadline-time.monotonic()))
    if any(thread.is_alive() for thread in threads):fail('pipe_close_unconfirmed')
    with reason_lock:reason_snapshot=sorted(reasons)
    result=dict(exit_code=process.returncode if process.returncode is not None else -1,timed_out=timed_out,
        child_pid=process.pid,child_exit_confirmed=process.returncode is not None,
        reasons=reason_snapshot,duration_seconds=round(time.monotonic()-started,6))
    for name in ('stdout','stderr'):
        with buffer_lock:
            entry=streams.get(name,dict(data=b'',total=None,closed=False))
            data,total=bytes(entry['data']),entry['total'];closed=entry['closed']
        try:result[name]=data.decode('utf8')
        except UnicodeError:result[name]='';result['reasons'].append(name+'_invalid_utf8')
        result[name+'_bytes']=total
        result[name+'_complete']=closed
    for thread,pipe in zip(readers,(process.stdout,process.stderr)):
        if not thread.is_alive():pipe.close()
    if process.poll() is None or any(thread.is_alive() for thread in threads):
        def reap_owned():
            # Retain the exact Popen handle until natural exit, then close its
            # own pipes. This daemon never signals, searches or retries a child.
            try:process.wait()
            except OSError:return
            for thread in threads:thread.join()
            process.stdout.close();process.stderr.close()
        threading.Thread(target=reap_owned,daemon=True,name='owned-cli-cleanup').start()
    return result


def execute(request,executable,expected_sha256,state_dir,authorization):
    r=contract.validate(request);exe=Path(executable);state=Path(state_dir);cwd=Path(r['cwd'])
    contract.require(exe.is_absolute() and exe.is_file() and not exe.is_symlink() and exe.stat().st_size<=350000000,'reviewed_absolute_executable')
    contract.require(contract.digest(exe.read_bytes())==expected_sha256,'executable_changed')
    request_hash=contract.digest(json.dumps(r,sort_keys=True,ensure_ascii=True).encode())
    a=authorization
    contract.require(isinstance(a,dict) and type(a.get('schema_version')) is int and a['schema_version']==1
        and a.get('request_id')==r['request_id'] and a.get('request_sha256')==request_hash
        and a.get('scope')=='bounded-text' and a.get('model')==r['model']
        and a.get('configuration_reviewed') is True and a.get('account_route_reviewed') is True
        and a.get('private_state_reviewed') is True and type(a.get('kill_owned_child_authorized')) is bool
        and isinstance(a.get('instruction_reference'),str) and 0<len(a['instruction_reference'])<=1024,'exact_reviewed_authorization_required')
    contract.require(a.get('configuration_snapshot_sha256')==configuration_snapshot(),'reviewed_configuration_changed')
    catalog=Path(a.get('model_catalog_path',''))
    contract.require(catalog.is_absolute() and catalog.is_file() and not catalog.is_symlink()
        and catalog.stat().st_size<=262144 and contract.digest(catalog.read_bytes())==a.get('model_catalog_sha256'),'reviewed_catalog_changed')
    catalog_text=catalog.read_text('utf8')
    contract.require(re.search(r'(?<![a-zA-Z0-9_.-])'+re.escape(r['model'])+r'(?![a-zA-Z0-9_.-])',catalog_text),'exact_model_absent_from_reviewed_catalog')
    contract.require(cwd.is_dir() and not cwd.is_symlink() and cwd==cwd.resolve(),'canonical_cwd_required')
    contract.require(not any((parent/'.git').exists() for parent in (cwd,*cwd.parents)),'text_runner_refuses_repository_cwd')
    contract.require(not next(cwd.iterdir(),None),'empty_cwd_required')
    contract.require(state.is_absolute() and state==state.resolve() and state!=cwd and cwd not in state.parents,'private_state_outside_cwd_required')
    state.mkdir(mode=0o700,parents=True,exist_ok=True)
    contract.require(not state.is_symlink(),'state_symlink')
    if os.name!='nt':
        contract.require(state.stat().st_uid==os.getuid() and state.stat().st_mode&0o077==0,'private_current_user_state_required')
    contract.require(not any((state/(r['request_id']+suffix)).exists() for suffix in ('.capture.json','.receipt.json')),
        'existing_result_preserved_no_dispatch')
    # Only version/catalog discovery is allowed before the durable model-attempt
    # claim. This command sends no prompt and cannot be treated as inference.
    version=subprocess.run([str(exe),'--version'],stdin=subprocess.DEVNULL,capture_output=True,
        env=child_environment(),timeout=10,creationflags=(subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0))
    contract.require(version.returncode==0 and not version.stderr and 0<len(version.stdout)<=1024
        and version.stdout.decode('utf8').strip()==a.get('cli_version'),'reviewed_cli_version_changed')
    identity=dict(schema_version=1,request_id=r['request_id'],request_sha256=request_hash,model=r['model'],
        executable_sha256=expected_sha256,cwd_sha256=contract.digest(str(cwd).encode()),
        policy_sha256=contract.digest(json.dumps(POLICY,sort_keys=True).encode()),
        authorization_sha256=contract.digest(json.dumps(a,sort_keys=True).encode()),
        claimed_at=time.time(),state='claimed_no_replay',automatic_retry=False)
    try:write_new(state/(r['request_id']+'.claim.json'),identity)
    except FileExistsError:raise contract.ContractError('request_claimed_no_replay') from None
    argv=[str(exe),'--model',r['model'],'--input-format','stream-json','--output-format','stream-json',
        '--print-timeout',str(r['timeout_seconds'])+'s','--disable-slash-commands','--settings',json.dumps(POLICY,separators=(',',':'))]
    if r.get('continuation_id'):argv+=['--conversation',r['continuation_id']]
    try:
        captured=capture_process(argv,contract.input_bytes(r),cwd,child_environment(),r['timeout_seconds']+5,
            r['max_output_bytes'],kill_owned=a['kill_owned_child_authorized'])
    except (OSError,ValueError):captured=dict(stdout='',stderr='',exit_code=-1,timed_out=False,reasons=['process_start_uncertain'])
    try:unchanged=exe.stat().st_size<=350000000 and contract.digest(exe.read_bytes())==expected_sha256
    except OSError:unchanged=False
    if not unchanged:captured.setdefault('reasons',[]).append('executable_changed_after_dispatch')
    write_new(state/(r['request_id']+'.capture.json'),captured)
    try:parsed=contract.normalize(r,captured)
    except (ValueError,UnicodeError,RecursionError,OSError) as error:
        parsed=dict(outcome='uncertain_protocol',reason=str(error) if isinstance(error,contract.ContractError) else 'invalid_native_capture')
    if captured.get('reasons'):parsed['outcome']='uncertain_transport'
    receipt={key:value for key,value in parsed.items() if key not in ('response','actual_model_execution_claimed')}
    receipt.update(evidence_origin='owned_live_cli_process',response_sha256=contract.digest(parsed.get('response','').encode()),
        duration_seconds=captured.get('duration_seconds'),exit_code=captured['exit_code'],
        child_pid=captured.get('child_pid'),child_exit_confirmed=captured.get('child_exit_confirmed',False),
        transport_reasons=captured.get('reasons',[]),automatic_retry=False,original_gui_attach_claimed=False,
        model_identity_attestation='vendor_reported_not_cryptographic' if parsed.get('model_evidence')=='vendor_reported_exact' else 'unverified')
    write_new(state/(r['request_id']+'.receipt.json'),receipt)
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('request')
    for name in ('executable','sha256','state-dir','authorization'):parser.add_argument('--'+name,required=True)
    args=parser.parse_args()
    try:print(json.dumps(execute(contract.read_json(args.request,600000),args.executable,args.sha256,args.state_dir,
        contract.read_json(args.authorization,100000)),sort_keys=True))
    except (contract.ContractError,OSError,UnicodeError,subprocess.TimeoutExpired) as error:
        print(json.dumps(dict(outcome='refused_or_uncertain',reason=str(error) if isinstance(error,contract.ContractError)
            else type(error).__name__,automatic_retry=False)));raise SystemExit(2)
