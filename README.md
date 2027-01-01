# 有数 · 撸货记账

> 进出一笔，心中有数。

有数是一款**纯本地运行**的进销存记账工具，面向撸货、囤货、副业出货与闲鱼/档口回收的朋友。它把「买入 — 入库 — 库存 — 卖出 — 利润」串成一条清晰的账，并在此基础上提供自定义售价、分享小卡片、行情在线表格、物流查询、本机密码锁与自动更新检测。

- 官网（GitHub Pages）：<https://yizhidaxiong.github.io/youshu/>
- 网页体验版：<https://yizhidaxiong.github.io/youshu/experience.html>
- 下载页：<https://yizhidaxiong.github.io/youshu/download.html>
- 当前版本：**v1.2**（1.2.0） · 2027-01-01（Android 显示适配修订）

> **在线版不会保存数据。** 网页体验版仅用于快速了解界面与功能，刷新或关闭页面后数据会丢失。正式记账请下载 Windows / Android 客户端，并定期导出 JSON 备份。

---

## 软件介绍

撸货和副业出货的账往往不复杂，但很碎：一批货分几次卖、不同平台券后价不同、快递单号一单多包裹、库存里还剩几件、每件打算卖多少、档口今天的报价表发在腾讯文档里……用表格记容易乱，用大型财务软件又太重。

有数只做一件事：**让你随时知道每批货投了多少钱、卖回多少钱、还剩什么、该卖多少。**

- 无需注册账号，不依赖云端服务，下载即用；
- 三端同源：Windows 桌面端、Android 客户端与网页体验版功能一致；
- 数据保存在本机，密码使用随机盐 + SHA-256 哈希保存；
- 支持 JSON 备份/恢复、CSV 批量导入、自动保存到应用私有目录（桌面端/Android）；
- 界面适配桌面与手机，字体经过放大优化，长时间记账更轻松。

---

## 下载方式

下载页提供 **夸克网盘** 与 **GitHub 直链** 两个入口，安装包内容完全一致，可按网络环境自由选择：

| 平台 | 文件 | 说明 |
| --- | --- | --- |
| Windows 10/11 64 位 | [`YouShu-Setup-1.2.0.exe`](https://github.com/yizhidaxiong/youshu/releases/download/v1.2.0/YouShu-Setup-1.2.0.exe) | NSIS 安装包，可选安装目录，创建桌面快捷方式；作为 Release `v1.2.0` 附件发布 |
| Android 8.0+ | [`downloads/YouShu-Android-1.2.0.apk`](downloads/YouShu-Android-1.2.0.apk) | 支持相册保存分享卡片、外链打开在线文档；2027-01-01 显示适配修订包（约 4.8 MB），同步作为 Release `v1.2.0` 附件发布 |
| 网页体验版 | [`demo/index.html`](demo/index.html) | 免安装，在线版不会保存数据 |

GitHub 文件直链（点击即下载，不是仓库主页）：

- 夸克网盘：<https://pan.quark.cn/s/4c77bb158a7e>（无需提取码）
- Windows（Release 附件）：`https://github.com/yizhidaxiong/youshu/releases/download/v1.2.0/YouShu-Setup-1.2.0.exe`
- Android（仓库 raw 直链）：`https://raw.githubusercontent.com/yizhidaxiong/youshu/main/downloads/YouShu-Android-1.2.0.apk`
- Android（Release 附件，与 raw 直链同一文件）：`https://github.com/yizhidaxiong/youshu/releases/download/v1.2.0/YouShu-Android-1.2.0.apk`

> Windows 安装包约 80 MB，超过 GitHub Git 数据接口对单文件大小的限制，因此以 Release 附件形式上传；Android 安装包与全部源码直接存放在仓库中，并在 Release `v1.2.0` 上传同一份附件作为备用入口。

SHA-256 校验值见下载页与 [`assets/config.js`](assets/config.js)。

---

## 功能说明

### 1. 买入管理

- 记录商品名称、品类、规格、数量、买入单价、收货平台、下单日期、签收日期、备注；
- 物流状态：`待发货 → 运输中 → 已签收`；到货状态：`在途 → 已入库`；
- 支持一单多包裹快递单号，输入单号自动匹配快递公司；
- 自动计算总成本；小计、筛选、搜索、展开物流详情；
- 已出货单号与入库单号自动核对，重复时提醒防止串单。

### 2. 卖出与财务统计

- 按买入批次部分卖出，自动扣减库存；
- 自动计算卖出金额、对应成本、净利润与利润率；
- 回款状态 `未回款 / 已回款` 与回款日期管理；
- 首页仪表盘显示累计投入、卖出金额、利润、待回款、在途货物价值、库存货品与近 8 个月利润走势。

### 3. 库存管理（v1.2 增强）

- 自动汇总所有剩余数量大于 0 的买入商品；
- **大图模式**与**标签视图**自由切换；
- 上传/更换库存图片（自动压缩，默认保存在本机并随 JSON 备份导出）；
- **自定义售价**：每件库存可单独设置售价，显示库存预计售价合计；售价仅用于展示与分享，不会自动写入卖出记录；
- **一键分享小卡片**：生成 800×1060 的库存分享图，包含商品图、名称、规格、剩余数量、售价与小票样式排版；支持保存图片、系统分享（可用时）与 Android 相册一键保存；
- **Windows 照片存储位置**：在「设置与数据 → 照片存储位置」自定义文件夹，新上传图片保存到该文件夹，不占本地存储；切换文件夹时自动迁移已有照片；可随时恢复默认。

### 4. 行情

- 仅保留「行情」：自行导入档口分享的腾讯文档、WPS 云文档等在线表格链接，以小卡片展示，点击后在应用内全屏查看（桌面端子窗口 / Android 对话框 / 网页 iframe）；
- 手动维护「行情参考价」，支持涨跌幅与备注，红涨绿跌符合国内习惯。

### 5. 财经速递与首页一言

- 首页每日一言接入 hitokoto API，可点击换一句；
- 财经速递通过免费公开财经接口获取资讯（替换原资讯速递），点击可跳转原文。

### 6. 物流查询

- 输入单号自动识别快递公司，点击「查」调用免费 UAPI 物流接口查询轨迹；
- Windows 与 Android 端通过原生桥接请求，避免浏览器跨域；网页端可填写自己的免费 UAPI Key；
- 仅在使用物流查询时发送快递单号与可选手机尾号，不发送账本数据。

### 7. 本机用户与安全（v1.2 增强）

- 首次引导可创建本机账户：用户名 + 至少 4 位密码；
- 密码使用随机盐 + SHA-256 哈希保存，不存明文；
- `Ctrl + Shift + L` 或右上角按钮一键锁定应用；
- **忘记密码重置**：重置前弹出醒目警告并需勾选确认，明确告知将清除本机账户、买入/卖出/库存、售价、图片、设置、UAPI Key、桌面端自动备份与自定义照片文件夹中的本应用图片；确认后彻底清空并回到首次使用状态，确保数据安全。

### 8. 自动更新检测（v1.2 新增）

- 启动后自动读取本仓库 `version.json`（桌面端走主进程、Android 走原生桥接、网页端走 fetch，失败静默不影响使用）；
- 发现版本号高于当前版本时，在应用内自动弹出更新内容并提供「前往下载页」按钮，同时显示右下角更新提示卡；
- 同一版本只自动提醒一次，可在「设置与数据 → 关于与更新」或页脚「检查更新」手动检查；
- 检查更新只请求 GitHub 公开的版本信息，不携带任何账本数据；
- 请前往下载页选择夸克网盘或 GitHub 直链下载新版本。
- **同版本号的修订包**（例如 2027-01-01 的 Android 显示适配修订，版本仍为 1.2.0）不会触发自动更新提示，请直接到下载页重新下载覆盖安装；覆盖安装会保留本机数据与登录状态。

### 9. 备份与迁移

- JSON 备份导出/导入恢复；
- CSV 模板下载与批量导入买入/卖出；
- 自动保存间隔设置；桌面端与 Android 端额外将自动备份写入应用私有目录（桌面端默认保留最近 20 份）；
- 页脚「关于应用」栏显示版本号 `v1.2`、检查更新、官网与下载页、用户协议入口。

---

## 仓库结构

```text
.
├─ index.html                 官网首页
├─ download.html              下载页（夸克网盘 + GitHub 直链）
├─ experience.html            体验页（嵌入网页体验版）
├─ assets/
│  ├─ style.css               官网样式
│  ├─ site.js                 官网交互
│  ├─ config.js               下载直链、网盘链接、版本与校验值
│  ├─ logo.png
│  └─ screenshots/            应用展示截图
├─ demo/index.html            网页体验版（在线版不会保存数据）
├─ downloads/
│  └─ YouShu-Android-1.2.0.apk Android 安装包（同时作为 Releases v1.2.0 附件；Windows 安装包见 Releases v1.2.0 附件）
├─ version.json               应用更新检测数据源
├─ docs/
│  ├─ GUIDE.md                详细功能说明与使用教程
│  └─ CHANGELOG.md            更新日志
└─ source/                    完整应用源码与构建配置
   ├─ app/                    单文件正式版源码
   ├─ desktop/                 Electron 桌面端源码
   ├─ android/                 Android 原生桥接与配置
   └─ tools/                   派生网页体验版、官网截图等脚本
```

---

## 本地运行与构建

### 官网

纯静态站点，直接双击 `index.html` 即可预览；或用任意静态服务器：

```bash
python -m http.server 8080
```

### 网页体验版

由 `source/tools/derive_web.py` 从正式版派生，在正式版基础上加入「在线版不会保存数据」水印。

### Windows 桌面端

```bash
cd source/desktop
npm install
npm start
```

打包（需在 Windows 下）：

```bash
npx electron-builder --win --x64 --dir
# 使用 rcedit 写入 icon.ico 后
npx electron-builder --win nsis --x64 --prepackaged dist/win-unpacked
```

### Android 端

`source/android` 为 Capacitor 工程的核心原生文件与配置。完整构建需要 Android SDK 与 JDK 17：

```bash
cd android
./gradlew assembleDebug
```

产物位于 `android/app/build/outputs/apk/debug/app-debug.apk`，复制并重命名为 `downloads/YouShu-Android-1.2.0.apk`。

Android 端显示适配要点（v1.2 修订）：运行主题固定浅色，状态栏 / 导航栏透明并由 `MainActivity` 按 `WindowInsets`（系统栏 + 刘海 + 输入法）为内容区补内边距；启动页改用 `core-splashscreen` 兼容主题与居中的 `splash_logo`，不再使用会被拉伸的位图；桌面图标前景由 `source/tools/gen_android_icons.py` 从 `logo.png` 提取白色图形并收进 66dp 安全区；WebView 锁定 `textZoom=100`，页面使用 `100dvh` 与 `overflow-x: clip` 适配窄屏。

---

## 发布新版本与更新推送

1. 修改应用源码中的 `APP_VERSION`（以及页脚/关于处显示的版本号），构建 Windows 与 Android 安装包；
2. Android 安装包放入 `downloads/`，并在 GitHub 仓库 Releases 中新建对应标签（如 `v1.2.1`），将 Windows 与 Android 安装包一并上传为附件（超过约 50 MB 的文件无法直接进入仓库）；
3. 同步更新 `assets/config.js` 与 `download.html` 中的文件名、版本号、下载直链、大小与 SHA-256；
4. 修改仓库根目录 `version.json` 的 `version`、`name`、`published_at`、`notes` 与 `download_url`（可保留当前 GitHub Pages 下载页地址）；
5. 提交并推送。客户端下次启动时检测到版本号更高，会自动弹出更新说明并引导前往下载页。

```json
{
  "version": "1.2.1",
  "name": "v1.2.1",
  "published_at": "2027-01-01",
  "notes": ["更新内容 1", "更新内容 2"],
  "download_url": "https://yizhidaxiong.github.io/youshu/download.html"
}
```

---

## 数据与隐私

- 账本数据仅保存在当前设备本地存储；桌面端自动备份在用户「文档/有数-自动备份」；
- 不上传交易记录、客户信息或库存照片；
- 仅在主动使用物流查询、在线文档、财经速递、首页一言或检查更新时向对应第三方发起请求；
- 忘记密码重置会清除全部本机用户数据，且不可恢复，请定期导出备份；
- 详细条款见应用内「用户协议与免责声明」。

---

## 赞助与联系

- 爱发电：<https://ifdian.net/a/NGStudio>
- 问题反馈：GitHub Issues
- 版权：© 2026 有数（MYS）版权所有。字体：MiSans（小米）。
