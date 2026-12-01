# FlowWall 版本分发仓

这个仓库是 FlowWall（动态壁纸桌面布局——将夜萧萧 1.0 版）的**版本分发目录**，不是源码仓库。

- 源码：<https://github.com/jiangyexiaoxiao/FlowWall>（private）
- 安装包：**Release 附件**，不在仓库正文里
- 版本清单：`versions.json`（版本号、日期、大小、SHA-256、下载直链、改动说明）

## 为什么安装包不放仓库正文

GitHub 单个文件硬上限 **100 MB**，而安装包每个 **116～208 MB**，普通 git / LFS 都放不进去（LFS 免费额度 1 GB 存储，8 个版本共 1.2 GB 会超额，超额后克隆和拉取直接失败）。所以安装包统一作为 **Release 附件**上传，单文件上限 2 GB，下载链接稳定，还能写版本说明。本仓库正文只保留 `README.md` 与 `versions.json` 两个小文件。

## 当前版本

| 版本 | 日期 | 大小 | 说明 |
|---|---|---|---|
| **1.6.3** | 2026-12-01 | 108.5 MB | 修复「窗口挂上了但桌面看不见」：改挂 WorkerW 壁纸层（Progman 无重定向位图，DWM 不参与合成）；新增桌面合成可见性验证；快捷方式改名「动动妖妖灵(版本号)」 |
| 1.6.1 | 2026-11-30 | 116.6 MB | 剑建模精修：3× 超采样、平行刃身 + 平滑收锋、暗钢剖面 + 锐白剑脊、暗钢云头剑格嵌宝石；剑气改为螺旋气尾 |
| 1.6.0 | 2026-11-30 | 116.6 MB | 重做为「清风剑气」：四边旋转飞剑、两层旋转剑气、命中插剑；并发上限 + 离屏预渲染 + 空闲停机根治卡顿；移除雷电 |
| 1.5.0 | 2026-11-30 | 116.6 MB | 「清风剑痕」：弧形月牙斩击 + 电流，剑速 / 时长 / 电流可调 |
| 1.4.0 | 2026-11-29 | 116.4 MB | 图片静态壁纸、导入入口改为导入文件、点击特效统一入口；删除定制壁纸与龙娘模块 |
| 1.3.0 | 2026-11-29 | 208.0 MB | 桌面挂载稳定性收尾：全屏误判、重启恢复、watchDog 看护 |
| 1.2.0 | 2026-11-29 | 208.0 MB | 桌面层级挂载重做：按 Progman → SHELLDLL_DefView → WorkerW 找宿主，修掉左上角黑块 |
| 1.1.0 | 2026-11-28 | 181.7 MB | 可打包安装（NSIS 免管理员）、托盘、配置持久化 |
| 1.0.0 | 2026-11-11 | 116.0 MB | 初版：本地视频循环播放、可打包 |

## 下载

最新版直达：<https://github.com/jiangyexiaoxiao/flowwall-releases/releases/latest>

单个版本：`https://github.com/jiangyexiaoxiao/flowwall-releases/releases/download/v{版本}/FlowWall-{版本}.exe`

例：<https://github.com/jiangyexiaoxiao/flowwall-releases/releases/download/v1.6.3/FlowWall-1.6.3.exe>

文件命名已统一成 ASCII 的 `FlowWall-<版本>.exe`（原始中文名 `动态壁纸桌面布局-将夜萧萧-<版本>.exe` 只是打包产物的默认名，内容一致）。

## 文件说明

| 文件 | 作用 | 路径要求 |
|---|---|---|
| `versions.json` | 版本清单：`latest`、每个版本的 `version` / `date` / `asset` / `size` / `sha256` / `download_url` / `note` | 必须在根目录 |
| `README.md` | 本说明 | — |

## 校验完整性

下载后可比对 `versions.json` 里的 `sha256`：

```powershell
Get-FileHash .\FlowWall-1.6.3.exe -Algorithm SHA256
```

## 安装

双击 exe，NSIS 静默/交互安装均可，装到当前用户目录，**不需要管理员权限**。静默覆盖安装：

```powershell
Start-Process -FilePath '.\FlowWall-1.6.3.exe' -ArgumentList @('/S','/D=F:\你的安装路径\FlowWall') -Wait
```

注意 `/D=` 后面**不能带引号**，且必须放在参数最后一位，否则安装器会静默退出但不写文件。

## 发版流程（给自己看）

1. 源码仓改完 → `npm run dist` → 产出 `out/动态壁纸桌面布局-将夜萧萧-<版本>.exe`。
2. 算 `sha256` 与字节数，更新本仓库 `versions.json`（新版本置顶，同时更新 `latest` / `updated`）。
3. 建 Release，tag 用 `v<版本>`，标题同 tag，正文写改动说明（缺 Release 时下面脚本加 `--create` 会自动建空壳）。
4. 上传附件（脚本自动重命名成 `FlowWall-<版本>.exe` 并跳过已存在的）：

   ```powershell
   F:\learnapp\python\python.exe tools\upload_release.py 1.6.3
   F:\learnapp\python\python.exe tools\upload_release.py 1.6.0 1.5.0 1.4.0      # 批量
   ```

   `tools/upload_release.py` 复用 `~/.git-credentials` 里的 github.com 凭据，不需要另配 token；单文件约 1.1 MB/s，116 MB 约 110 秒。
5. commit + push `versions.json` 与 README 表格。
6. 旧版本永远不要删——它们是回滚路径。

## 注意

- 不要把源码、截图、测试日志放进这个仓库，它们属于源码仓的 `docs/`。
- 不要移动 `versions.json`，也不要改 Release 的 tag 或附件名——会让已发出去的下载链接失效。
