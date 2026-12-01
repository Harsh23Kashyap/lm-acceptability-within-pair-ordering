// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Claim {
  id: string;
  text: string;
  label: string;
  evidence: string[];
  display_values: string[];
}

export interface Measure {
  label: string;
  value: string;
  claim: string;
}

export interface Case {
  id: string;
  title: string;
  role: string;
  sample: string;
  verdict: { text: string; mark: string; seeds: string; claim: string } | null;
  interval: { diff: number; lo: number; hi: number; claim: string } | null;
  measures: Measure[];
  claims: string[];
  beside: { heading: string; claim: string }[];
}

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  cases: Case[];
  margin: { value: number; claim: string };
  checks: Record<string, string | number>;
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.cases) || !data.margin) throw new Error("unexpected data shape");
  return data;
}
