import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Lab Notebook | Ravia",
  description: "Research notes and works in progress."
};

export default function LabNotebookPage() {
  return <main className="interiorPage">
    <p className="interiorIndex">05 / Lab Notebook</p>
    <p className="eyebrow">Work in progress</p>
    <h1>Lab Notebook</h1>
    <p className="interiorLead">Inquiry includes revision, uncertainty, and unexpected results.</p>
    <div className="interiorRule" />
    <h2>Notebook pages</h2>
    <p><Link className="cardLink" href="/lab-notebook/global-workspace">Global Workspace</Link></p>
    <Link className="backLink" href="/">← Return to the index</Link>
  </main>;
}
