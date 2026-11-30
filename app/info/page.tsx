import type { Metadata } from "next";
import styles from "./page.module.css";

export const metadata: Metadata = {
  title: "Info-access | Ravia",
  description: "A research program on memory, information access, and adaptive agents."
};

const stages = [
  ["01", "Weeks 1–2", "Accept the human data", "Audit provenance, runs, labels, event timing, anatomy, motion and preprocessing. Begin with ds004086, then assess ds001510.", "In progress"],
  ["02", "Weeks 3–5", "Retrieval & monitoring", "Compare task and nuisance baselines with regularized logistic regression and a small neural network; examine recognition, confidence and regional activity.", "Planned"],
  ["03", "Weeks 6–8", "Reinstatement & integration", "Reproduce a narrow narrative-memory result, then study recall similarity, shared schemas and supported regional coordination.", "Planned"],
  ["04", "Week 9", "Mechanisms & benchmark", "Separate data-supported findings, literature-motivated proposals and engineering hypotheses. Validate the benchmark before full-agent evaluation.", "Planned"],
  ["05", "Weeks 10–12", "Artificial agents", "Compare information sharing and observation policies against simple baselines, interventions and unfamiliar tasks.", "Planned"],
  ["06", "Weeks 13–14", "Transfer", "Test a frozen controller in chatbot/tool and simulated robot settings; report retraining separately.", "Planned"],
  ["07", "Weeks 15–16", "Consolidate & release", "Preserve negative results and release the report, code, configurations, manifests and demonstrations.", "Planned"]
];

export default function InfoPage() {
  return <main className={styles.page}>
    <section className={styles.hero}>
      <div className={styles.eyebrow}>Ravia research <span>/</span> 01</div>
      <h1>Info<span>–</span>access</h1>
      <div className={styles.intro}><p>How does information become available for memory, judgment and action?</p><p>A research program connecting human neuroimaging with controlled tests of artificial agents.</p></div>
      <a className={styles.jump} href="#progress">Explore the work <span>↓</span></a>
    </section>
    <section className={styles.status} id="progress">
      <div><div className={styles.label}>Current stage <span className={styles.dot} /></div><h2>Start with the evidence.</h2></div>
      <div><p>We have inventoried both datasets and inspected a complete raw pilot participant. Missing responses, cohort exclusions and a field-map inconsistency need review before preprocessing and modeling.</p><div className={styles.statusLine}>01 / DATA AUDIT <span>IN PROGRESS</span></div></div>
    </section>
    <section className={styles.datasets}>
      <div className={styles.sectionHead}><span>01 / DATA</span><h2>Two windows into memory</h2></div>
      <div className={styles.datasetGrid}>
        <article><span className={styles.number}>01</span><h3>Recognition & confidence</h3><p>Word recognition under fMRI, with old/new judgments and confidence prompts. The released inventory includes participants excluded from the published analysis.</p><a href="https://openneuro.org/datasets/ds004086">Explore ds004086 ↗</a></article>
        <article><span className={styles.number}>02</span><h3>Narrative & recall</h3><p>Intact narratives and recall data for studying story-specific and shared representations. One participant is documented as missing recall data.</p><a href="https://openneuro.org/datasets/ds001510">Explore ds001510 ↗</a></article>
      </div>
    </section>
    <section className={styles.roadmap}>
      <div className={styles.sectionHead}><span>02 / ROADMAP</span><h2>From observation<br />to intervention.</h2></div>
      <div>{stages.map(([n,time,title,description,status]) => <article className={styles.stage} key={n}><span className={styles.stageNumber}>{n}</span><div><div className={styles.time}>{time}</div><h3>{title}</h3><p>{description}</p></div><span className={styles.stageStatus}>{status}</span></article>)}</div>
    </section>
    <footer className={styles.footer}><span>RAVIA / INFO-ACCESS</span><p>Research in progress. Timing is prospective; no predictive or mechanistic result is claimed yet.</p></footer>
  </main>;
}
