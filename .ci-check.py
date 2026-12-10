import re, sys

ok = fail = 0
def chk(cond, msg):
    global ok, fail
    if cond: ok += 1; print("OK   " + msg)
    else: fail += 1; print("FAIL " + msg)

# 1. 工作流结构
w = open('.github/workflows/build.yml', encoding='utf-8').read()
chk('needs: codejock' in w, 'rat job 依赖 codejock')
chk('/t:Codejock.ToolkitPro.Static' in w, '目标工程名正确')
chk('Configuration="Static Release"' in w, '使用 Static Release 配置')
chk(w.count('/p:Platform=x86') == 1, 'codejock job 平台 x86')
chk(w.count('/p:Platform=Win32') == 1, 'rat job 平台 Win32')
chk('_XTPLIB_VISUALSTUDIO_VERSION=vc160' in w, '覆盖库名宏为 vc160')
chk('runs-on: windows-2022' in w, '使用固定镜像 windows-2022')
chk('windows-latest' not in w, '未使用 windows-latest')
chk('if-no-files-found: error' in w, '产物缺失即失败')

# 2. 工程文件
for p in ['worldgh0st/Client/Client.vcxproj', 'worldgh0st/Server/Server.vcxproj']:
    t = open(p, encoding='utf-8', errors='replace').read()
    chk('G:\\XTP' not in t, p + ' 无本机绝对路径')
    chk('$(SolutionDir)..\\xtp\\Source' in t or 'Server' in p, p + ' 头文件路径(Server 不依赖 XTP)')
    chk('$(SolutionDir)..\\xtp\\lib\\vc160' in t or 'Server' in p, p + ' 库路径(Server 不依赖 XTP)')
    chk('<PlatformToolset>v143</PlatformToolset>' in t, p + ' 工具集 v143')
    chk('v142' not in t and 'v140' not in t and 'v120' not in t, p + ' 无旧工具集残留')
    chk('<UseOfMfc>Static</UseOfMfc>' in t, p + ' MFC 静态')
    chk('<CharacterSet>MultiByte</CharacterSet>' in t, p + ' MBCS')
    rc = re.findall(r'<ResourceCompile>(.*?)</ResourceCompile>', t, re.S)
    chk(all('AdditionalIncludeDirectories' in b for b in rc), p + ' rc 有 include 路径')

# 3. 资源依赖存在
import os
chk(os.path.exists('vendor/xtp-v18.5-min.7z'), 'XTP 源码包在仓库内')
chk(os.path.getsize('vendor/xtp-v18.5-min.7z') < 100 * 1024 * 1024, 'XTP 包小于 GitHub 100MiB 单文件上限')
chk(os.path.exists('worldgh0st/Public/zlib/zlib.lib'), 'zlib.lib 存在')

# 4. 源码完整性（抽查关键文件）
for f in ['worldgh0st/Server/ServerDlg.cpp', 'worldgh0st/Client/Client.cpp',
          'worldgh0st/Client/PaneColorSet.cpp', 'worldgh0st/Server/Plugins/FileManager.cpp']:
    chk(os.path.exists(f), '存在 ' + f)

print("\n通过 %d / 失败 %d" % (ok, fail))
sys.exit(1 if fail else 0)
