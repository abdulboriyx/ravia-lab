import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Global Workspace | Ravia Lab Notebook",
  description: "A Lab Notebook page for Global Workspace."
};

export default function GlobalWorkspacePage() {
  return <main className="interiorPage">
    <p className="interiorIndex">Lab Notebook / Global Workspace</p>
    <p className="eyebrow">Lab Notebook</p>
    <h1>Global Workspace</h1>
    <p className="interiorLead">A space for notes and research in progress.</p>
    <div className="interiorRule" />
    <p>Notes will appear here as the work develops.</p>
    <Link className="backLink" href="/lab-notebook">← Back to the Lab Notebook</Link>
  </main>;
}
