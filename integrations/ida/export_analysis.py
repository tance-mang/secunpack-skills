"""Run manually inside licensed IDA with IDAPython; never executes the sample."""
import json
from datetime import datetime, timezone
import ida_kernwin
import ida_funcs
import idautils

def export():
    path=ida_kernwin.ask_file(True,'secunpack-analysis.json','Export selected database analysis')
    if not path:return
    funcs=[{'address':hex(ea),'name':ida_funcs.get_func_name(ea),'xrefs':[hex(x.frm) for x in idautils.XrefsTo(ea)][:100]} for ea in idautils.Functions()]
    strings=[{'address':hex(s.ea),'text':str(s)} for s in idautils.Strings()]
    with open(path,'w',encoding='utf-8') as f:json.dump({'summary':'IDA database export; not a vulnerability verdict','source_time':datetime.now(timezone.utc).isoformat(),'functions':funcs[:10000],'strings':strings[:10000]},f,ensure_ascii=False,indent=2)
export()
