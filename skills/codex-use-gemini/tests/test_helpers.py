"""Synthetic protocol/authority fixtures and local child I/O, never a vendor call."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import uuid

spec=importlib.util.spec_from_file_location('portable_gemini_runner',Path(__file__).resolve().parents[1]/'scripts/live_runner.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
c=runner.contract


class Helpers(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve();self.cwd=self.root/'empty';self.cwd.mkdir()
        self.state=self.root/'state';self.sid=str(uuid.uuid4());self.rid=str(uuid.uuid4())
        self.request=dict(schema_version=1,request_id=self.rid,backend='agy',model='gemini-synthetic-high',
            cwd=str(self.cwd),prompt='Review the supplied synthetic arithmetic.',tools='none',
            timeout_seconds=1,max_output_bytes=200000)
        self.exe=Path(sys.executable).resolve();self.hash=c.digest(self.exe.read_bytes())
        self.catalog=self.root/'synthetic-catalog.txt';self.catalog.write_text('gemini-synthetic-high\n',encoding='utf8')
        self.auth=dict(schema_version=1,request_id=self.rid,scope='bounded-text',model=self.request['model'],
            request_sha256=c.digest(json.dumps(self.request,sort_keys=True,ensure_ascii=True).encode()),
            instruction_reference='synthetic unit test authority',configuration_reviewed=True,account_route_reviewed=True,
            private_state_reviewed=True,kill_owned_child_authorized=False,configuration_snapshot_sha256='synthetic-snapshot',
            model_catalog_path=str(self.catalog),model_catalog_sha256=c.digest(self.catalog.read_bytes()),cli_version='synthetic-version')
        for target,value in (('configuration_snapshot',lambda:'synthetic-snapshot'),):
            mock=patch.object(runner,target,value);mock.start();self.addCleanup(mock.stop)

    def rows(self):
        return [dict(event='init',conversation_id=self.sid,init=dict(model=self.request['model'],cwd=str(self.cwd),permission_mode='strict')),
            dict(event='step_update',step_update=dict(conversation_id=self.sid,step_index=0,step_type='user_input',state='DONE')),
            dict(event='step_update',step_update=dict(conversation_id=self.sid,step_index=1,step_type='agent_response',state='DONE')),
            dict(event='result',result=dict(conversation_id=self.sid,status='SUCCESS',response='Synthetic reviewed answer',num_turns=1))]

    def capture(self,rows=None,**kwargs):
        return dict(stdout='\n'.join(json.dumps(row) for row in (self.rows() if rows is None else rows)),
            stderr='',exit_code=0,timed_out=False,**kwargs)

    def execute(self):
        with patch.object(runner.subprocess,'run',return_value=subprocess.CompletedProcess([],0,b'synthetic-version\n',b'')):
            return runner.execute(self.request,self.exe,self.hash,self.state,self.auth)

    def test_offline_plan_cannot_launch_or_infer_live_execution(self):
        plan=c.plan(self.request)
        self.assertFalse(plan['execution_ready']);self.assertNotIn(self.request['prompt'],plan['argv_preview'])
        parsed=c.normalize(self.request,self.capture())
        self.assertEqual(parsed['outcome'],'accepted_capture');self.assertFalse(parsed['actual_model_execution_claimed'])
        self.assertEqual(parsed['model_evidence'],'vendor_reported_exact')

    def test_malformed_model_turn_target_tool_and_diagnostic_are_rejected(self):
        for fault in ('tool','subagent','cwd','second_user','wrong_target','permission','missing_model','timeout','stderr'):
            with self.subTest(fault=fault):
                rows=self.rows();capture=self.capture(rows)
                if fault=='tool':rows[2]['step_update']['step_type']='tool'
                elif fault=='subagent':rows[2]['step_update']['subagent_info']={'synthetic':True}
                elif fault=='cwd':rows[0]['init']['cwd']='.'
                elif fault=='second_user':rows.insert(2,copy.deepcopy(rows[1]))
                elif fault=='wrong_target':rows[2]['step_update']['conversation_id']=str(uuid.uuid4())
                elif fault=='permission':rows[0]['init']['permission_mode']='request-review'
                elif fault=='missing_model':rows[0]['init'].pop('model')
                else:
                    capture['stderr']='synthetic diagnostic' if fault=='stderr' else 'AGY_ERROR: {"reason":"print_timeout"}'
                capture['stdout']='\n'.join(json.dumps(row) for row in rows)
                try:self.assertNotEqual(c.normalize(self.request,capture)['outcome'],'accepted_capture')
                except c.ContractError:pass
        with self.assertRaises(c.ContractError):c.strict_json('{"duplicate":1,"duplicate":2}')

    def test_frame_budget_accepts_chunking_but_remains_finite(self):
        rows=self.rows();progress=copy.deepcopy(rows[2]);progress['step_update']['state']='ACTIVE'
        rows[2:2]=[progress]*300
        self.assertEqual(c.normalize(self.request,self.capture(rows))['outcome'],'accepted_capture')
        rows[2:2]=[progress]*c.MAX_EVENTS
        with self.assertRaises(c.ContractError):c.normalize(self.request,self.capture(rows))

    def test_active_second_turn_and_reordered_response_are_not_current_turn_proof(self):
        for fault in ('active_second_user','response_before_user','empty_tool_marker','system_diagnostic','response_after_done'):
            rows=self.rows()
            if fault=='active_second_user':
                extra=copy.deepcopy(rows[1]);extra['step_update'].update(state='ACTIVE',step_index=2);rows.insert(-1,extra)
            elif fault=='response_before_user':rows[1],rows[2]=rows[2],rows[1]
            elif fault=='response_after_done':
                extra=copy.deepcopy(rows[2]);extra['step_update']['state']='ACTIVE';rows.insert(-1,extra)
            elif fault=='system_diagnostic':rows[2]['step_update'].update(step_type='system_message',text_delta='AGY_ERROR: synthetic timeout')
            else:rows[2]['step_update']['tool_info']={}
            with self.subTest(fault=fault),self.assertRaises(c.ContractError):c.normalize(self.request,self.capture(rows))

    def test_saved_transport_failures_cannot_be_promoted_by_reparsing(self):
        for update in (dict(reasons=['executable_changed_after_dispatch']),dict(child_exit_confirmed=False),
            dict(stderr_bytes=1),dict(stdout_bytes=1),dict(stdout_complete=False),dict(child_exit_confirmed=None),
            dict(stdout_complete=0),dict(stderr_complete='unknown'),dict(reasons={})):
            capture=self.capture();capture.update(update)
            result=c.normalize(self.request,capture)
            self.assertNotEqual(result['outcome'],'accepted_capture');self.assertEqual(result['model_evidence'],'unverified')

    def test_ndjson_unicode_separator_and_invalid_native_cwd(self):
        rows=self.rows();rows[-1]['result']['response']='synthetic\u2028answer\u2029text'
        capture=self.capture(rows);capture['stdout']='\n'.join(json.dumps(row,ensure_ascii=False) for row in rows)+'\n'
        self.assertEqual(c.normalize(self.request,capture)['outcome'],'accepted_capture')
        rows[0]['init']['cwd']=str(self.cwd)+'\0'
        with self.assertRaises(c.ContractError):c.normalize(self.request,self.capture(rows))

    def test_snapshot_detects_existing_customization_content_changes(self):
        # Call the original function, independent of this test's launch stub.
        home=self.root/'home';plugin=home/'.gemini/config/plugins/synthetic'
        plugin.mkdir(parents=True);file=plugin/'helper.py';file.write_text('# first',encoding='utf8')
        # The fixture patches launch metadata; reload an isolated module for hashing.
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        before=module.configuration_snapshot(home);file.write_text('# changed',encoding='utf8')
        self.assertNotEqual(before,module.configuration_snapshot(home))
        (plugin/'credentials.json').write_text('synthetic do-not-read',encoding='utf8')
        with self.assertRaises(module.contract.ContractError):module.configuration_snapshot(home)

    def test_claim_precedes_only_attempt_and_receipt_has_no_answer(self):
        def invoke(argv,stdin,cwd,env,timeout,budget,**kwargs):
            self.assertTrue((self.state/(self.rid+'.claim.json')).exists())
            self.assertEqual(argv[0],str(self.exe));self.assertNotIn(self.request['prompt'],argv)
            self.assertIn(self.request['prompt'].encode(),stdin);self.assertNotIn('OPENAI_API_KEY',env)
            self.assertFalse(kwargs['kill_owned'])
            return self.capture(child_pid=1,child_exit_confirmed=True)
        with patch.object(runner,'capture_process',side_effect=invoke) as launched:
            receipt=self.execute();self.assertEqual(receipt['outcome'],'accepted_capture')
            self.assertNotIn('Synthetic reviewed answer',json.dumps(receipt))
            with self.assertRaises(c.ContractError):self.execute()
            self.assertEqual(launched.call_count,1)

    def test_start_failure_keeps_claim_and_has_no_retry(self):
        with patch.object(runner,'capture_process',side_effect=OSError('synthetic')) as launched:
            receipt=self.execute();self.assertEqual(receipt['outcome'],'uncertain_transport')
            with self.assertRaises(c.ContractError):self.execute()
            self.assertEqual(launched.call_count,1)

    def test_changed_catalog_scope_and_existing_result_stop_before_dispatch(self):
        for fault in ('catalog','scope','old_result'):
            with self.subTest(fault=fault),patch.object(runner,'capture_process',side_effect=AssertionError('must not launch')):
                original=copy.deepcopy(self.auth)
                if fault=='catalog':self.auth['model_catalog_sha256']='wrong'
                elif fault=='scope':self.auth['scope']='not-authorized'
                else:
                    self.state.mkdir(mode=0o700,exist_ok=True)
                    (self.state/(self.rid+'.capture.json')).write_text('retain unknown result')
                with self.assertRaises(c.ContractError):self.execute()
                self.auth=original

    def test_concurrent_io_is_bounded_without_a_vendor(self):
        program="import sys;sys.stderr.write('x'*4000);sys.stderr.flush();data=sys.stdin.buffer.read();sys.stdout.buffer.write(data)"
        result=runner.capture_process([sys.executable,'-c',program],b'y'*50000,self.root,os.environ.copy(),5,100000)
        self.assertEqual(result['stdout'],'y'*50000);self.assertEqual(len(result['stderr']),4000)
        self.assertTrue(result['child_exit_confirmed']);self.assertFalse(result['reasons'])

    def test_timeout_can_terminate_only_explicitly_authorized_owned_fixture(self):
        result=runner.capture_process([sys.executable,'-c','import time;time.sleep(5)'],b'',self.root,os.environ.copy(),.05,10000,kill_owned=True)
        self.assertTrue(result['timed_out']);self.assertTrue(result['child_exit_confirmed']);self.assertIn('deadline',result['reasons'])

    def test_graceful_timeout_reports_uncertainty_without_termination(self):
        result=runner.capture_process([sys.executable,'-c','import time;time.sleep(.15)'],b'',self.root,os.environ.copy(),.02,10000)
        self.assertTrue(result['timed_out']);self.assertTrue(result['child_exit_confirmed']);self.assertIn('deadline',result['reasons'])

    def test_live_child_timeout_retains_flushed_prefix_and_unknown_exit(self):
        marker=self.root/'fixture-exited.txt'
        program="import sys,time,pathlib;print('synthetic-ready',flush=True);time.sleep(3.7);pathlib.Path(sys.argv[1]).write_text('done')"
        result=runner.capture_process([sys.executable,'-c',program,str(marker)],b'',self.root,os.environ.copy(),.02,10000)
        self.assertTrue(result['timed_out']);self.assertFalse(result['child_exit_confirmed'])
        self.assertIn('synthetic-ready',result['stdout']);self.assertGreater(result['stdout_bytes'],0)
        deadline=time.monotonic()+5
        while not marker.exists() and time.monotonic()<deadline:time.sleep(.05)
        self.assertTrue(marker.exists(),'owned fixture must exit naturally')

    def test_sustained_output_failure_reasons_and_storage_remain_bounded(self):
        marker=self.root/'flood-fixture-exited.txt'
        program=("import os,time,pathlib,sys;end=time.monotonic()+3.5\n"
            "while time.monotonic()<end:os.write(1,b'x'*4096)\n"
            "pathlib.Path(sys.argv[1]).write_text('done')")
        result=runner.capture_process([sys.executable,'-c',program,str(marker)],b'',self.root,os.environ.copy(),.02,1024)
        self.assertLessEqual(len(result['stdout'].encode()),1024);self.assertLessEqual(len(result['reasons']),4)
        self.assertIn('stdout_budget',result['reasons'])
        deadline=time.monotonic()+5
        while not marker.exists() and time.monotonic()<deadline:time.sleep(.05)
        self.assertTrue(marker.exists())


if __name__=='__main__':unittest.main()
