# Device Confirmation H5 Demo (Vite + React)

用于展示 AIR Device Confirmation 新逻辑的可交互 H5 页面，适合业务演示与流程说明。

## 功能

- Lenovo 企业汇报风：科技感深色背景 + 卡片化流程布局
- 可交互决策：`Yes` / `No` / `Continue Anyway` / `Reset`
- 实时状态区：根据分支展示处理结果与当前路径
- 双语切换：支持中英文一键切换（页面右上角）
- 演示模式：支持更聚焦的 Presentation Mode
- 响应式：适配手机与电脑

## 项目结构

```text
h5-device-confirmation/
├─ index.html
├─ package.json
├─ vite.config.js
├─ README.md
└─ src/
   ├─ App.jsx        # 文案、交互逻辑、流程结构
   ├─ main.jsx       # React 入口
   └─ styles.css     # Lenovo 风格主题与响应式样式
```

## 本地运行

```bash
cd h5-device-confirmation
npm install
npm run dev
```

默认开发地址：`http://localhost:5173`

## 构建与预览

```bash
npm run build
npm run preview
```

## 文字修改位置

- 所有页面文案集中在 `src/App.jsx` 的 `COPY` 常量中。
- 如果只需要英文展示，可保留 `COPY.en` 并删除 `COPY.zh`。
