"""Persistent deterministic step runner; no arbitrary commands or agent runtime."""
import json,time
from .core import now
class Workflow:
 def __init__(self,store):self.store=store
 def create(self,task,finding,policy,case):
  self.store.get(task,'task')
  if case not in ('sqli','xss'):raise ValueError('仅内置 Web 案例')
  if self.store.get(finding,'finding')['task']!=task or self.store.get(policy,'policy')['task']!=task:raise ValueError('记录不属于任务')
  data=dict(task=task,finding=finding,policy=policy,case=case,status='pending',cursor=0,steps=[dict(name=n,status='pending') for n in ('verify','check','report','retest')],created=now())
  with self.store.db:return self.store.add('workflow',data)
 def save(self,ident,w):
  with self.store.db:self.store.db.execute('UPDATE records SET data=? WHERE id=?',(json.dumps(w,ensure_ascii=False),ident))
 def advance(self,ident,confirmed=False):
  w=self.store.get(ident,'workflow')
  if w['status']=='stopped':raise ValueError('已停止；请先恢复')
  if w['cursor']>=len(w['steps']):return w
  step=w['steps'][w['cursor']]
  if step['name'] in ('verify','retest') and not confirmed:
   step['status']='needs_confirmation';self.save(ident,w);return w
  if self.store.get(w['task'],'task')['status']!='active':raise ValueError('任务未激活')
  start=time.monotonic();step.update(status='running',started=now());self.save(ident,w)
  try:
   if step['name'] in ('verify','retest'):
    from .validation import verify
    result=verify(self.store,w['finding'],w['case'],step['name']=='retest')
    if result['status'] in ('blocked','inconclusive'):raise ValueError(result.get('reason',result['status']))
   elif step['name']=='check':result=self.store.check(w['finding'],w['policy'])
   else:result=self.store.report(w['finding'],w['policy'])
   step.update(status='done',result=result,evidence_id=w['finding']);w['cursor']+=1
   w['status']='done' if w['cursor']==len(w['steps']) else 'pending'
  except (ValueError,OSError) as exc:step.update(status='failed',error=str(exc));w['status']='failed'
  step['elapsed_ms']=round((time.monotonic()-start)*1000);self.save(ident,w);return w
 def control(self,ident,action):
  w=self.store.get(ident,'workflow')
  if action not in ('stop','resume'):raise ValueError('未知控制动作')
  w['status']='stopped' if action=='stop' else 'pending';self.save(ident,w);return w
