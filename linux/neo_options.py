#!/usr/bin/env python3
"""Translate Neo Test 6 launcher options into safe, NUL-delimited launch settings."""
import os, re, sys

def resolve(text, flavor, existing):
    amd = flavor == 'amd'
    options={'graphics_mode':'default','preload_threads':'auto' if amd else 'high','frame_rate':'60','stream_budget':'default'}
    if amd: options.update(fsr_fg_version='default',heap_first_lane='default',coherent_views='default',no_live_quads='default',cores='default')
    else: options['pipeline_misses']='worker'
    for line in text.lstrip('\ufeff').splitlines():
        line=re.split('[;#]',line,maxsplit=1)[0].strip()
        if not line: continue
        key,sep,value=line.partition('='); key=key.strip().lower()
        if not sep or key not in options:
            print('options.ini: unknown option ignored: '+line, file=sys.stderr); continue
        options[key]=value.strip().lower()
    rules={'graphics_mode':r'default|low|lowest','preload_threads':r'high|auto','frame_rate':r'30|40|60|120|240' if amd else r'30|40|60', 'stream_budget':r'default|[1-9][0-9]{0,6}', 'fsr_fg_version':r'default|[0-9]+(?:\.[0-9]+){0,2}', 'heap_first_lane':r'default|on|off','coherent_views':r'default|on|off','no_live_quads':r'default|on|off','cores':r'default|fast|ccd|title|free','pipeline_misses':r'worker|wait'}
    for k,v in options.items():
        if not re.fullmatch(rules[k],v): raise ValueError(f'options.ini: invalid {k}={v}')
    result={}
    def set_default(k,v):
        if k not in existing: result[k]=v
    if options['preload_threads']=='high' and not (not amd and options['graphics_mode']!='default'): set_default('LARP_PRELOAD_THREADS','high')
    if not (options['graphics_mode']!='default' and options['frame_rate']=='60'): set_default('LARP_FRAME_RATE',options['frame_rate'])
    if options['graphics_mode']!='default': set_default('LARP_GRAPHICS_MODE',options['graphics_mode'])
    if amd:
        for k,var,on in [('heap_first_lane','LARP_HEAP_FIRST_LANE','1'),('coherent_views','LARP_COHERENT_VIEWS','1'),('no_live_quads','LARP_NO_LIVE_QUADS','all')]:
            if options[k]!='default': set_default(var,on if options[k]=='on' else '0')
        if options['cores']!='default': set_default('LARP_CORES',options['cores'])
        if options['fsr_fg_version']!='default': set_default('LARP_FSR_FG_VERSION',options['fsr_fg_version'])
    elif options['pipeline_misses']=='worker': set_default('LARP_ASYNC_PIPELINES','1')
    args=[] if options['stream_budget']=='default' else ['--stream-budget',options['stream_budget']]
    return result,args

def main():
    path,flavor=sys.argv[1:]
    try:
        try:
            with open(path,encoding='utf-8-sig') as f: text=f.read()
        except FileNotFoundError: text=''
        env,args=resolve(text,flavor,os.environ)
    except (ValueError,OSError,UnicodeError) as e:
        print(f'Neo options: {e}',file=sys.stderr); return 1
    out=sys.stdout.buffer
    for k,v in env.items(): out.write(('E'+k+'='+v).encode()+b'\0')
    for v in args: out.write(('A'+v).encode()+b'\0')
    return 0
if __name__=='__main__': sys.exit(main())
