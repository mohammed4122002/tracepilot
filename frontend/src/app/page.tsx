"use client";
import { Activity, ArrowUpRight, CircleDollarSign, Cpu, Layers3, ShieldCheck, Sparkles, Workflow } from "lucide-react";
const metrics = [
 {label:"Total requests",value:"—",note:"Connect an API key to begin",icon:Activity},
 {label:"Success rate",value:"—",note:"Calculated from ingested traces",icon:ShieldCheck},
 {label:"Tokens processed",value:"—",note:"Input + output tokens",icon:Cpu},
 {label:"Estimated cost",value:"$—",note:"Based on configured model prices",icon:CircleDollarSign}
];
const features = [
 {title:"Trace explorer",text:"Inspect each run and follow its span hierarchy.",icon:Workflow},
 {title:"Cost intelligence",text:"Understand token usage and estimated model spend.",icon:CircleDollarSign},
 {title:"Evaluation signals",text:"Record scores and reasons against individual traces.",icon:Sparkles}
];
export default function Home() {
 return <main className="shell">
  <aside className="sidebar"><div className="brand"><span className="brand-mark"><Activity size={19}/></span><span>tracepilot</span></div><div className="workspace-label">WORKSPACE</div><a className="nav-item active"><Layers3 size={17}/> Overview</a><a className="nav-item"><Workflow size={17}/> Traces <span className="soon">API</span></a><a className="nav-item"><Sparkles size={17}/> Evaluations</a><a className="nav-item"><CircleDollarSign size={17}/> Cost analytics</a><div className="sidebar-bottom"><div className="avatar">TP</div><div><strong>Demo workspace</strong><small>Local preview</small></div></div></aside>
  <section className="main"><header className="topbar"><div><span className="eyebrow">OBSERVABILITY / OVERVIEW</span><h1>System overview</h1></div><div className="status"><span/> API integration ready</div></header>
   <section className="hero"><div className="hero-copy"><div className="eyebrow gold">LLM ENGINEERING, WITH CLARITY</div><h2>See what your AI<br/><em>is really doing.</em></h2><p>One workspace for traces, model usage, cost signals, and evaluation results across your AI applications.</p><a href="http://localhost:8000/docs" target="_blank" rel="noreferrer" className="primary-btn">Explore API docs <ArrowUpRight size={16}/></a></div><div className="orb-wrap"><div className="orb"><div className="orb-core"><Activity size={34}/></div></div><span className="orb-tag tag-one">TRACE · 001</span><span className="orb-tag tag-two">SIGNALS LIVE</span></div></section>
   <div className="section-heading"><div><span className="eyebrow">YOUR TELEMETRY</span><h3>Key metrics</h3></div><span className="muted">Waiting for first trace</span></div>
   <section className="metric-grid">{metrics.map(({label,value,note,icon:Icon})=><article className="metric-card" key={label}><div className="metric-top"><span>{label}</span><Icon size={18}/></div><strong>{value}</strong><small>{note}</small></article>)}</section>
   <div className="section-heading feature-heading"><div><span className="eyebrow">BUILT FOR AI TEAMS</span><h3>From black box to clear signal</h3></div></div>
   <section className="feature-grid">{features.map(({title,text,icon:Icon},i)=><article className="feature-card" key={title}><div className="feature-icon"><Icon size={19}/></div><span className="feature-number">0{i+1}</span><h4>{title}</h4><p>{text}</p></article>)}</section>
   <footer>TRACEPILOT <span>·</span> AI OBSERVABILITY PLATFORM <span className="footer-right">MVP FOUNDATION / v0.1.0</span></footer>
  </section>
 </main>;
}
