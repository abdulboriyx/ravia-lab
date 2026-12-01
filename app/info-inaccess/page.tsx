import type { Metadata } from "next";
import styles from "./page.module.css";

export const metadata: Metadata = {
  title: "Info-inaccess | Ravia",
  description: "Research progress on memory, information access, and adaptive agents."
};

const stages = [
  { number: "01", title: "Accept the human data", status: "Pilot audited", text: "Inventories, provenance checks and small imaging pilots are in place. Exact event-to-scanner timing and independent image review remain open." },
  { number: "02", title: "Retrieval and monitoring", status: "Exploratory", text: "Initial task, nuisance, logistic and small neural models have been compared on a small train and validation sample. Full-cohort evaluation and regional maps are still ahead." },
  { number: "03", title: "Reinstatement and integration", status: "Preparing", text: "A narrative-memory pilot is verified. A published behavioral score array was reproduced; neural reinstatement has not yet been reproduced." },
  { number: "04", title: "Mechanisms and benchmark", status: "Upcoming", text: "Turn findings into clearly labeled hypotheses and validate the benchmark before evaluating a full agent." },
  { number: "05", title: "Build and test agents", status: "Upcoming", text: "Compare information-sharing and observation strategies with simple baselines and interventions." },
  { number: "06", title: "Test transfer", status: "Upcoming", text: "Evaluate a frozen controller in a tool-using assistant and a simulated robot, under clean and noisy observations." },
  { number: "07", title: "Consolidate and release", status: "Upcoming", text: "Complete robustness checks and prepare the report, code, manifests and demonstrations." },
];

export default function InfoInaccessPage() {
  return <main className={styles.page}>
    <section className={styles.hero}>
      <div className={styles.eyebrow}>Ravia research <span>/</span> progress journal</div>
      <h1>Info<span>–</span>access</h1>
      <div className={styles.heroGrid}>
        <p className={styles.lead}>How does information become available for memory, judgment and action?</p>
        <div><p className={styles.intro}>A research program connecting human memory data with controlled tests of artificial agents.</p><a className={styles.jump} href="#roadmap">Explore the research</a></div>
      </div>
    </section>
    <section className={styles.snapshot} aria-labelledby="snapshot-title">
      <div><p className={styles.label}>Current picture · 1 December 2026</p><h2 id="snapshot-title">Building the evidence.</h2><p>Early data and model work is underway. The results so far are exploratory and do not establish a mechanism of memory or a validated neural prediction.</p></div>
      <div className={styles.metrics}>
        <div><strong>53</strong><span>participants in the provisional recognition cohort</span></div>
        <div><strong>6</strong><span>participants in the initial imaging pilot</span></div>
        <div><strong>480</strong><span>archived behavioral scores reproduced exactly</span></div>
      </div>
    </section>
    <section className={styles.work} aria-labelledby="work-title">
      <div className={styles.sectionHeading}><p className={styles.label}>What we have learned</p><h2 id="work-title">Progress, with context.</h2></div>
      <div className={styles.cards}>
        <article><p className={styles.tag}>Recognition & confidence</p><h3>Models have a first comparison</h3><p>Task and nuisance baselines, logistic regression and a small neural network were tested on four training participants and one validation participant. This is a feasibility check, not a final estimate of performance.</p></article>
        <article><p className={styles.tag}>Narrative memory</p><h3>A behavioral calculation reproduced</h3><p>All 480 values in an archived recall-score array were reproduced from the study’s rubric totals. The mapping between graders and participant identities still needs confirmation.</p></article>
        <article><p className={styles.tag}>Timing sensitivity</p><h3>The timing question stays open</h3><p>Scanner and task clocks have not been independently matched. A fixed set of timing shifts is being used to understand how assumptions affect exploratory results.</p></article>
      </div>
    </section>
    <section className={styles.roadmap} id="roadmap" aria-labelledby="roadmap-title">
      <div className={styles.sectionHeading}><p className={styles.label}>The plan</p><h2 id="roadmap-title">From human data<br />to tested ideas.</h2></div>
      <div className={styles.stageList}>{stages.map(stage => <article className={styles.stage} key={stage.number}><span className={styles.stageNumber}>{stage.number}</span><div><h3>{stage.title}</h3><p>{stage.text}</p></div><span className={styles.status}>{stage.status}</span></article>)}</div>
    </section>
    <section className={styles.next} aria-labelledby="next-title"><p className={styles.label}>What comes next</p><div><h2 id="next-title">Review, prepare, compare.</h2><p>Obtain independent imaging review, expand the recognition cohort, and complete the held-out evaluation. In parallel, verify the narrative study’s participant mapping and prepare a narrow neural reproduction.</p></div></section>
    <footer className={styles.footer}><span>Ravia / Info-access</span><p>Research in progress. No participant-level data is displayed. Updated 1 December 2026.</p></footer>
  </main>;
}
