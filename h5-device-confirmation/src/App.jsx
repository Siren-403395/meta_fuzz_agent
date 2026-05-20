import { useMemo, useState } from 'react'

const COPY = {
  en: {
    title: 'Device Confirmation Flow Update',
    prompt:
      'Do you currently have access to the affected device so you can follow the troubleshooting steps?',
    actions: { yes: 'Yes', no: 'No', continue: 'Continue Anyway', reset: 'Reset' },
    legend: 'Decision Simulation',
    branch: {
      yes: 'Proceed with troubleshooting',
      no: 'Guide customer to return when device is available',
      continue: 'Allow continuation with warning'
    },
    warning:
      'Troubleshooting accuracy may be limited without direct access to the affected device',
    statusReady: 'Select a decision to preview the new processing logic.',
    flowTitle: 'Interactive Flow Map',
    statusTitle: 'Live Status',
    pathTitle: 'Active Path',
    pathNone: 'No branch selected',
    pathYes: 'Start → Device Confirmation → Yes → Proceed with troubleshooting',
    pathNo: 'Start → Device Confirmation → No → Guide customer to return',
    pathContinue: 'Start → Device Confirmation → No → Continue Anyway (with warning)',
    language: '中文',
    fullscreen: 'Presentation Mode'
  },
  zh: {
    title: '设备确认流程更新',
    prompt: '你现在是否可以直接接触到故障设备，并按步骤进行排查？',
    actions: { yes: '是', no: '否', continue: '仍要继续', reset: '重置' },
    legend: '决策模拟',
    branch: {
      yes: '继续排障流程',
      no: '引导客户待设备可用后再处理',
      continue: '带警告继续处理'
    },
    warning: '在无法直接接触故障设备时，排障准确性可能受限',
    statusReady: '请选择一个分支以预览新的处理逻辑。',
    flowTitle: '交互式流程图',
    statusTitle: '状态提示',
    pathTitle: '当前路径',
    pathNone: '未选择分支',
    pathYes: '开始 → 设备确认 → 是 → 继续排障',
    pathNo: '开始 → 设备确认 → 否 → 引导客户稍后返回',
    pathContinue: '开始 → 设备确认 → 否 → 仍要继续（显示警告）',
    language: 'EN',
    fullscreen: '演示模式'
  }
}

export default function App() {
  const [decision, setDecision] = useState('none')
  const [lang, setLang] = useState('en')
  const [presentation, setPresentation] = useState(false)

  const t = COPY[lang]

  const status = useMemo(() => {
    if (decision === 'yes') return { tone: 'ok', text: t.branch.yes, path: t.pathYes }
    if (decision === 'no') return { tone: 'neutral', text: t.branch.no, path: t.pathNo }
    if (decision === 'continue') return { tone: 'warn', text: t.warning, path: t.pathContinue }
    return { tone: 'idle', text: t.statusReady, path: t.pathNone }
  }, [decision, t])

  return (
    <div className={`page ${presentation ? 'presentation' : ''}`}>
      <div className="bg-grid" />
      <main className="container">
        <header className="hero card">
          <div className="topbar">
            <p className="chip">AIR / Support Workflow</p>
            <div className="top-actions">
              <button className="ghost" onClick={() => setLang((v) => (v === 'en' ? 'zh' : 'en'))}>{t.language}</button>
              <button className="ghost" onClick={() => setPresentation((v) => !v)}>{t.fullscreen}</button>
            </div>
          </div>
          <h1>{t.title}</h1>
          <p className="prompt">{t.prompt}</p>

          <div className="actions" aria-label={t.legend}>
            <button onClick={() => setDecision('yes')}>{t.actions.yes}</button>
            <button onClick={() => setDecision('no')}>{t.actions.no}</button>
            <button className="ghost" onClick={() => setDecision('continue')}>{t.actions.continue}</button>
            <button className="reset" onClick={() => setDecision('none')}>{t.actions.reset}</button>
          </div>
        </header>

        <section className="flow card">
          <h2>{t.flowTitle}</h2>
          <div className="timeline">
            <article className="node active"><h3>Start</h3></article>
            <span className="arrow">→</span>
            <article className="node active"><h3>Device Confirmation</h3></article>
            <span className="arrow">→</span>
            <article className={`node ${decision === 'yes' ? 'active yes' : ''}`}><h3>{t.actions.yes}</h3><p>{t.branch.yes}</p></article>
            <article className={`node ${decision === 'no' || decision === 'continue' ? 'active no' : ''}`}><h3>{t.actions.no}</h3><p>{t.branch.no}</p></article>
            <article className={`node ${decision === 'continue' ? 'active warn' : ''}`}><h3>{t.actions.continue}</h3><p>{t.branch.continue}</p></article>
          </div>
        </section>

        <section className={`status card ${status.tone}`}>
          <h2>{t.statusTitle}</h2>
          <p>{status.text}</p>
          <hr />
          <h3>{t.pathTitle}</h3>
          <p>{status.path}</p>
        </section>
      </main>
    </div>
  )
}
