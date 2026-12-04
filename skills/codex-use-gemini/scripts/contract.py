"""Offline request planning and saved Antigravity text-capture validation only."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import uuid

MAX_EVENTS=1024


class ContractError(ValueError):pass


def require(value,reason):
    if not value:raise ContractError(reason)


def strict_json(text):
    def pairs(items):
        result={}
        for key,value in items:
            require(key not in result,'duplicate_json_key');result[key]=value
        return result
    def constant(value):raise ContractError('nonfinite_json')
    try:return json.loads(text,object_pairs_hook=pairs,parse_constant=constant)
    except (ValueError,TypeError,RecursionError) as error:raise ContractError('invalid_json') from error


def digest(data):return hashlib.sha256(data).hexdigest()


def exact_id(value):
    try:require(isinstance(value,str) and str(uuid.UUID(value))==value,'canonical_uuid_required')
    except (ValueError,AttributeError):raise ContractError('canonical_uuid_required') from None
    return value


def validate(value):
    require(isinstance(value,dict) and type(value.get('schema_version')) is int and value['schema_version']==1,'request_schema')
    exact_id(value.get('request_id'));model=value.get('model')
    require(value.get('backend')=='agy','only_agy_protocol_supported')
    require(isinstance(model,str) and re.fullmatch(r'gemini-[a-z0-9][a-z0-9._-]{0,100}',model)
        and not set(model.split('-'))&{'auto','latest','default','orchestrator'},'explicit_model_required')
    require(isinstance(value.get('cwd'),str) and Path(value['cwd']).is_absolute()
        and not any(c in value['cwd'] for c in ('\0','\r','\n')),'absolute_cwd_required')
    require(value.get('tools')=='none','text_only_contract')
    prompt=value.get('prompt');require(isinstance(prompt,str) and 0<len(prompt.encode())<=32768,'prompt_budget')
    context=value.get('context',[]);require(isinstance(context,list) and len(context)<=8,'context_count')
    total=len(prompt.encode())
    for item in context:
        require(isinstance(item,dict) and set(item)=={'label','text'} and isinstance(item['label'],str)
            and 0<len(item['label'])<=120 and isinstance(item['text'],str) and len(item['text'].encode())<=32768,'context_shape')
        total+=len(item['text'].encode())
    require(total<=65536,'combined_input_budget')
    for key,low,high in (('timeout_seconds',1,300),('max_output_bytes',256,1048576)):
        require(type(value.get(key)) is int and low<=value[key]<=high,key)
    if value.get('continuation_id') is not None:exact_id(value['continuation_id'])
    return value


def input_bytes(request):
    validate(request)
    content=request['prompt'] if not request.get('context') else json.dumps(
        dict(task=request['prompt'],approved_context=request['context']),ensure_ascii=False)
    return (json.dumps(dict(event='user',message=dict(content=content)),ensure_ascii=False)+'\n').encode()


def plan(request):
    value=validate(request)
    argv=['agy','--model',value['model'],'--input-format','stream-json','--output-format','stream-json',
        '--print-timeout',str(value['timeout_seconds'])+'s']
    if value.get('continuation_id'):argv+=['--conversation',value['continuation_id']]
    return dict(schema_version=1,request_id=value['request_id'],argv_preview=argv,stdin_preview=input_bytes(value).decode(),
        cwd=value['cwd'],execution_ready=False,automatic_retry=False,no_shell=True,
        blocking_gate='Offline preview: current CLI, entitlement, effective policy and authorization remain unverified.')


def normalize(request,capture):
    r=validate(request)
    require(isinstance(capture,dict) and type(capture.get('exit_code')) is int
        and type(capture.get('timed_out')) is bool,'capture_shape')
    stdout,stderr=capture.get('stdout'),capture.get('stderr')
    require(isinstance(stdout,str) and isinstance(stderr,str),'capture_text')
    require(len(stdout.encode())<=r['max_output_bytes'] and len(stderr.encode())<=65536,'capture_budget')
    result=dict(schema_version=1,request_id=r['request_id'],outcome='uncertain',requested_model=r['model'],
        reported_model=None,model_evidence='unverified',session_id=None,response='',automatic_retry=False,
        stdout_sha256=digest(stdout.encode()),stderr_sha256=digest(stderr.encode()),
        evidence_origin='offline_saved_capture',actual_model_execution_claimed=False)
    flags=('child_exit_confirmed','stdout_complete','stderr_complete')
    if (capture.get('reasons') or ('reasons' in capture and not isinstance(capture['reasons'],list))
            or any(key in capture and (type(capture[key]) is not bool or capture[key] is not True) for key in flags)
            or ('stderr_bytes' in capture and (type(capture['stderr_bytes']) is not int or capture['stderr_bytes']!=0))
            or ('stdout_bytes' in capture and (type(capture['stdout_bytes']) is not int or capture['stdout_bytes']!=len(stdout.encode())))):
        return dict(result,reason='incomplete_or_changed_transport_evidence')
    if capture['timed_out'] or capture['exit_code']!=0 or stderr:return dict(result,reason='transport_or_diagnostic')
    lines=stdout.split('\n')
    if lines and lines[-1]=='':lines.pop()
    lines=[line[:-1] if line.endswith('\r') else line for line in lines]
    require(3<=len(lines)<=MAX_EVENTS,'event_count')
    require(all(0<len(line.encode())<=65536 for line in lines),'event_budget')
    rows=[strict_json(line) for line in lines]
    require(all(isinstance(row,dict) for row in rows),'event_shape')
    require(rows[0].get('event')=='init' and rows[-1].get('event')=='result'
        and all(row.get('event')=='step_update' for row in rows[1:-1]),'single_current_turn_envelope')
    sid=exact_id(rows[0].get('conversation_id'));init=rows[0].get('init');final=rows[-1].get('result')
    require(isinstance(init,dict) and isinstance(final,dict),'native_envelope')
    require(final.get('conversation_id')==sid,'terminal_session_changed')
    if r.get('continuation_id'):require(sid==r['continuation_id'],'continuation_changed')
    require(isinstance(init.get('cwd'),str) and not any(char in init['cwd'] for char in ('\0','\r','\n'))
        and Path(init['cwd']).is_absolute(),'native_cwd_changed')
    try:require(Path(init['cwd']).resolve()==Path(r['cwd']).resolve(),'native_cwd_changed')
    except (OSError,RuntimeError,ValueError):raise ContractError('native_cwd_changed') from None
    result.update(session_id=sid,reported_model=init.get('model'),reported_permission_mode=init.get('permission_mode'))
    if init.get('model')!=r['model']:return dict(result,reason='model_unverified_or_changed')
    require(init.get('permission_mode')=='strict','native_permission_mode_changed')
    users=[];responses=[];user_indices=set();response_indices=set();last_index=-1;response_started=False;user_done=False;response_done=False
    for row in rows[1:-1]:
        step=row.get('step_update');require(isinstance(step,dict),'step_shape')
        require(step.get('conversation_id')==sid and type(step.get('step_index')) is int and step['step_index']>=0,
            'step_identity')
        require(step.get('state') in ('ACTIVE','DONE') and not step.get('error') and 'tool_info' not in step
            and 'subagent_info' not in step,'tool_or_error_event')
        require(step['step_index']>=last_index,'step_order_changed');last_index=step['step_index']
        kind=step.get('step_type')
        require(kind in ('user_input','agent_response','checkpoint'),'unknown_or_tool_step')
        require('diagnostic' not in step,'unreviewed_diagnostic')
        if kind=='checkpoint':require(step['state']=='DONE','system_step_state')
        if kind=='user_input':
            require(not response_started and not user_done,'additional_or_late_user_turn')
            user_indices.add(step['step_index'])
            if step['state']=='DONE':user_done=True
        elif kind=='agent_response':
            require(user_done and not response_done,'response_before_user_or_after_done')
            response_started=True;response_indices.add(step['step_index'])
            if step['state']=='DONE':response_done=True
        if step['state']=='DONE':
            if kind=='user_input':users.append(step['step_index'])
            elif kind=='agent_response':responses.append(step['step_index'])
    require(len(user_indices)==len(response_indices)==len(users)==len(responses)==1
        and users[0]<responses[0],'current_turn_unverified')
    response=final.get('response')
    require(final.get('status')=='SUCCESS' and not final.get('error') and not final.get('denied_actions')
        and type(final.get('num_turns')) is int and final['num_turns']>=1,'native_result_not_successful')
    require(isinstance(response,str) and 0<len(response.strip()) and len(response.encode())<=r['max_output_bytes'],'response_budget')
    usage=final.get('usage',{});require(isinstance(usage,dict),'usage_shape')
    counts={}
    for key in ('input_tokens','output_tokens','thinking_tokens','cache_read_tokens','total_tokens'):
        if key in usage:
            require(type(usage[key]) is int and usage[key]>=0,'usage_count');counts[key]=usage[key]
    return dict(result,outcome='accepted_capture',model_evidence='vendor_reported_exact',response=response,
        user_step=users[0],response_step=responses[0],usage=counts)


def read_json(path,limit):
    path=Path(path);require(path.is_file() and path.stat().st_size<=limit,'input_file_budget')
    return strict_json(path.read_text('utf-8-sig'))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('plan','parse'));parser.add_argument('request');parser.add_argument('capture',nargs='?')
    args=parser.parse_args()
    try:
        request=read_json(args.request,600000)
        if args.action=='plan':require(args.capture is None,'unexpected_capture');result=plan(request)
        else:require(args.capture is not None,'missing_capture');result=normalize(request,read_json(args.capture,8000000))
        print(json.dumps(result,ensure_ascii=True))
    except (ContractError,OSError,UnicodeError) as error:
        print(json.dumps(dict(outcome='refused',reason=str(error) if isinstance(error,ContractError) else type(error).__name__,automatic_retry=False)))
        raise SystemExit(2)
