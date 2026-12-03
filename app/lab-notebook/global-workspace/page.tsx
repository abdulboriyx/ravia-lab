import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import styles from "./page.module.css";

export const metadata: Metadata = {
  title: "Global Workspace | Ravia Lab Notebook",
  description: "Exploratory experiments on local processing, shared workspaces, and recurrence."
};

const figures = [
  { file: "activation-heatmap.png", title: "Workspace activations", alt: "Heatmap of mean activation differences between square and circle trials in seven workspace units over three time steps.", description: "Mean unit activation for square trials minus circle trials, for one model initialization. Unit ordering and signs are arbitrary; this is not a direct measure of information." },
  { file: "persistence-curve.png", title: "Recall across time", alt: "Line chart comparing the trained shape readout with intact and disabled recurrence across the stimulus and two blank steps.", description: "The same output head is read at each step, with and without recurrence. It was trained only at the final step, so earlier scores do not measure all information in the workspace." },
  { file: "ablation-results.png", title: "Connection interventions", alt: "Grouped bar chart comparing intact, broadcast-disabled, and recurrence-disabled performance across shape, integration, and recall tasks.", description: "Post-training interventions on Model C. Disabling broadcast disconnects its only path to the output; the dots show results for individual model initializations." }
];

export default function GlobalWorkspacePage() {
  return <main className={`interiorPage ${styles.page}`}>
    <p className="interiorIndex">Lab Notebook / Global Workspace</p>
    <p className="eyebrow">Exploratory research</p>
    <h1>Global Workspace</h1>
    <p className="interiorLead">A small experiment in information sharing and memory.</p>
    <div className="interiorRule" />
    <section className={styles.intro}>
      <p>Three small neural networks compare local processing, a feedforward workspace, and a recurrent workspace. We test simple symbolic shape, color, and delayed-recall tasks, then intervene on the trained recurrent model.</p>
      <p>These are synthetic demonstrations with deliberately chosen information constraints. They do not establish a biological mechanism or evidence of consciousness.</p>
      <a href="https://github.com/abdulboriyx/ravia-lab/tree/main/research/global-workspace">Explore the code, data and methods</a>
    </section>
    <section className={styles.results} aria-labelledby="results-title">
      <p className="eyebrow">Measurements</p><h2 id="results-title">Experiments &amp; interventions</h2>
      <p>The three models have 290–299 parameters and were trained on the same splits and schedule. The figures use three model initializations and a shared, previously inspected test set.</p>
      {figures.map((figure) => <figure className={styles.figure} key={figure.file}>
        <h3>{figure.title}</h3>
        <Image src={`/research/global-workspace/${figure.file}`} alt={figure.alt} width={1660} height={1000} sizes="(max-width: 800px) 90vw, 1000px" />
        <figcaption>{figure.description}</figcaption>
      </figure>)}
      <p className={styles.note}>The recall task uses a two-step blank delay. The plots and results are exploratory; the simple symbolic combinations repeat across train and test sets.</p>
    </section>
    <Link className="backLink" href="/lab-notebook">← Back to the Lab Notebook</Link>
  </main>;
}
