"""Translate ChatHeads UI only. Never run the downloaded plugin."""
import json, re, subprocess, sys
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = 'https://raw.githubusercontent.com/minhdepzai11200-hash/John-Herry-Repo/main/'
ID = 'com.tweakhay.chatheads'
OUT = 'packages/' + ID + '.json'
LABELS = dict(apps='显示应用悬浮球', snap='松手后自动贴边', haptic='松手时振动',
              float='选择应用后用悬浮窗打开', kbview='使用主屏幕视图支持键盘输入',
              floatSize='悬浮窗宽度（占屏幕宽度的百分比）', size='悬浮球大小（点）', opacity='不透明度（%）')
NOTE = '轻点悬浮球打开应用列表。选择应用后可拖动窗口，拖动右下角 ◢ 调整大小，轻点 ✕ 关闭。关闭“选择应用后用悬浮窗打开”后，应用会全屏打开。'
WORDS = {
    'Ứng dụng':'应用', 'đang mở…':'正在打开…', 'Tìm ứng dụng...':'搜索应用…',
    'Yêu thích':'收藏', 'Gần đây':'最近使用', 'Tất cả ứng dụng':'全部应用',
    'Không tìm thấy ứng dụng':'未找到应用', 'không hiện được - chạm để mở app':'无法显示，轻点打开应用',
    'Tìm ứng dụng…':'搜索应用…', 'Đóng':'关闭', 'Hủy':'取消', 'Lưu':'保存',
    'Cài đặt':'设置', 'Thêm vào yêu thích':'添加到收藏', 'Bỏ yêu thích':'取消收藏',
    'Xóa':'删除', 'Tìm kiếm':'搜索', 'Mở':'打开', 'Đang mở…':'正在打开…'
}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(name): return json.loads(Path(name).read_text(encoding='utf8'))
def fetch(path):
    with urlopen(Request(ROOT+path,headers={'User-Agent':'ChatHeads-ZH'}),timeout=40) as r:
        require(r.url.startswith(ROOT), 'unexpected source')
        return json.loads(r.read(4000000))
def write(path,obj):
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
def main():
    index=read('repo.json')
    items=index['packages']
    old=[p for p in items if p['id']==ID]
    require(len(old)<=1,'duplicate id')
    if len(sys.argv)>1:
        p=read(sys.argv[1])
    else:
        info=next(x for x in fetch('repo.json')['packages'] if x['id']==ID)
        file=info['file']
        require(re.fullmatch(r'packages/com\.tweakhay\.chatheads-[0-9.]+\.json',file),'unexpected package path')
        p=fetch(file)
        require(info['version']==p['version'],'version mismatch')
    require(p['id']==ID and not p.get('app') and re.fullmatch(r'\d+\.\d+\.\d+',p['version']),'unexpected target or version')
    version=p['version']+'-zh1'
    if old:
        num=lambda v: tuple(map(int,v.split('-')[0].split('.')))
        if num(version)<num(old[0]['version']) or (num(version)==num(old[0]['version']) and old[0]['version']!=version):
            return
    require([x.get('key') for x in p['prefs']]==[*LABELS,None] and p['prefs'][-1]['kind']=='note','review new settings')
    for x in p['prefs']:
        x['title']=LABELS[x['key']] if x.get('key') else NOTE
    script=p['script']
    for src,dst in WORDS.items():
        for quote in ('"',"'",chr(96)):
            script=script.replace(quote+src+quote,quote+dst+quote)
    for line in script.splitlines():
        if line.strip().startswith('//'): continue
        require(not re.search(r'[À-ÖØ-öø-ÿĂăĐđĨĩŨũƠơƯưẠ-ỹ]',line.split('//')[0].replace('…','').replace('✕','').replace('◢','').replace('↻','')),'review unmapped text')
    require('搜索应用…' in script and '全部应用' in script,'missing UI labels')
    subprocess.run(['node','--check'],input='(function(){\n'+script+'\n});',text=True,check=True)
    p.update(name='悬浮聊天',version=version,section='多任务',script=script,
             description='通过悬浮球搜索并打开应用，支持收藏、最近使用、贴边和窗口缩放。简体中文。')
    entry={k:p[k] for k in ['id','name','version','author','description','section']}
    entry.update(file=OUT,icon='https://minhdepzai11200-hash.github.io/John-Herry-Repo/icons/'+ID+'.png')
    if old: items[items.index(old[0])]=entry
    else: items.insert(0,entry)
    write(OUT,p)
    write('chatheads-zh.json',dict(name='悬浮聊天 · 简体中文',description='仅包含悬浮聊天，保留上游插件标识。',packages=[dict(p,icon=entry['icon'])]))
    write('repo.json',index)
if __name__=='__main__': main()
