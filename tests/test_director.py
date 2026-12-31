"""Local checks. No service credentials, downloads or real project files."""
import unittest
from pathlib import Path
import subprocess, sys, os, shutil, tempfile, json
ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/"skills"/"ai-video-director-codex"
sys.path.insert(0,str(DIR/"hooks"))
sys.path.insert(0,str(DIR/"scripts"))
import prompt_selfcheck_codex as check
from _ff import FF,FP

class TestDirector(unittest.TestCase):
    def test_time(self):
        self.assertIn('[修正]',check.scan('总时长：1秒\n镜头1（0–2秒）：画面'))
    def test_cut(self):
        def story(x):
            return '模型：Seedance\n总时长：4秒\n接缝：无\n镜头1（0–2秒）：'+x+'\n在场：甲\n镜头2（2–4秒）：甲已经站在桥头。\n在场：甲'
        self.assertIn('[省略]',check.scan(story('甲走到桥头。')))
        self.assertNotIn('[省略]',check.scan(story('甲拔腿冲出去。')))
    def test_pace(self):
        self.assertIn('[节奏]',check.scan('平均半秒一个镜头'))
        self.assertNotIn('[节奏]',check.scan('停住半秒。'))
    def test_kling_routes(self):
        self.assertEqual(check.route('模型：可灵 4.5，沿用即梦的旧设计'), 'Kling')
        self.assertEqual(check.route('渠道: KLING 3.0'), 'Kling')
        self.assertEqual(check.route('Kling / HappyWan'), '待确认')
        self.assertEqual(check.route('可灵活动作'), '待确认')
        self.assertEqual(check.route('模型：即梦\n对照可灵许愿稿'), 'Seedance')
        self.assertEqual(check.route('模型：HappyWan'), 'Happy One')

    def test_kling_examples(self):
        scene, shots = [(DIR/'examples'/f'kling-{kind}.txt').read_text(encoding='utf8')
                        for kind in ('scene','shots')]
        self.assertIn('整场描述',check.scan(scene))
        self.assertIn('Kling｜3 镜',check.scan(shots))
        for item in (scene, shots):
            self.assertNotIn('[修正]',check.scan(item))
            self.assertNotIn('未确认路线',check.scan(item))
        self.assertIn('[修正]',check.scan(shots.replace('6–8秒','6–9秒')))
        self.assertIn('未识别镜头标题',check.scan('模型：可灵\n稿型：许愿式\n镜头1 错误格式'))

    def test_structure(self):
        for f in ROOT.rglob('*.json'):
            if '.state' not in f.parts:json.loads(f.read_text(encoding='utf8'))
        for f in DIR.rglob('*.py'):
            compile(f.read_text(encoding='utf8'),str(f),'exec')
    @unittest.skipUnless(shutil.which(FF) and shutil.which(FP),'needs FFmpeg + ffprobe')
    def test_first_view(self):
        with tempfile.TemporaryDirectory() as w:
            src=Path(w)/'in.mp4';dst=Path(w)/'out.mp4'
            subprocess.run([FF,'-v','error','-f','lavfi','-i',"color=c=black:s=240x136:r=24:d=2,drawbox=c=white:t=fill:enable='gte(n,24)'",'-c:v','libx264',str(src)],check=True)
            subprocess.run([sys.executable,'-B',str(DIR/'scripts/first_view.py'),str(src),str(dst),'--start','9','--before','24'],check=True)
            raw=subprocess.check_output([FF,'-v','error','-i',str(dst),'-vf','crop=4:4,format=gray','-f','rawvideo','-'])
            self.assertEqual(len(raw),15*16)
            self.assertLess(max(raw),8)
if __name__=='__main__':unittest.main()
