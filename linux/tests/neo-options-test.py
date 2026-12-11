#!/usr/bin/env python3
import importlib.util, pathlib, unittest
p=pathlib.Path(__file__).resolve().parents[1]/'neo_options.py'
s=importlib.util.spec_from_file_location('neo_options',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_amd(self):
  out,args=m.resolve('PRELOAD_THREADS = HIGH # hi\nframe_rate=30\nstream_budget=2000\nheap_first_lane=off\nno_live_quads=on\ncores=ccd\ngraphics_mode=low\n', 'amd', {})
  self.assertEqual(out['LARP_PRELOAD_THREADS'],'high'); self.assertEqual(out['LARP_HEAP_FIRST_LANE'],'0'); self.assertEqual(out['LARP_NO_LIVE_QUADS'],'all'); self.assertEqual(args,['--stream-budget','2000'])
 def test_overrides_and_defaults(self):
  out,args=m.resolve('preload_threads=high\nframe_rate=30', 'amd', {'LARP_PRELOAD_THREADS':'4','LARP_FRAME_RATE':'40'})
  self.assertNotIn('LARP_PRELOAD_THREADS',out); self.assertNotIn('LARP_FRAME_RATE',out)
 def test_auto(self):
  out,_=m.resolve('preload_threads=auto','amd',{}); self.assertNotIn('LARP_PRELOAD_THREADS',out)
 def test_bad(self):
  with self.assertRaises(ValueError): m.resolve('preload_threads=high;ignored\nstream_budget=bad','amd',{})
 def test_invalid(self):
  with self.assertRaises(ValueError): m.resolve('preload_threads=bogus','amd',{})
 def test_nvidia_graphics_mode(self):
  out,_=m.resolve('graphics_mode=low','nvidia',{}); self.assertNotIn('LARP_PRELOAD_THREADS',out); self.assertNotIn('LARP_FRAME_RATE',out); self.assertEqual(out['LARP_ASYNC_PIPELINES'],'1')
if __name__=='__main__': unittest.main()
