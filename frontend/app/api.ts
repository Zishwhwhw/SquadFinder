export const roles = ["Frontend","Backend","UI/UX","QA","Mobile","DevOps","Data Science","Fullstack"];
export const days = ["Pn","Wt","Śr","Cz","Pt","So","Nd"];
export const times = ["Rano","Po południu","Wieczór"];

export type Person = {
  id: number; name: string; field: string; year: number; primary_role: string;
  secondary_role: string; availability: string[]; github_url: string;
  bio: string; skills: Record<string,number>;
};
export type Me = Person & { email: string; telegram_handle: string; telegram_connected: boolean };

export async function api<T>(url: string, method = "GET", data?: unknown): Promise<T> {
  const response = await fetch("/api" + url, {
    method,
    headers: { "Content-Type": "application/json", "X-Squad": "1" },
    body: data === undefined ? undefined : JSON.stringify(data),
    cache: "no-store",
  });
  const result = await response.json().catch(() => null);
  if (!response.ok) throw new Error(result?.detail || "Serwer jest niedostępny.");
  return result;
}

export function techName(name: string) {
  const labels: Record<string,string> = {
    sql: "SQL", postgresql: "PostgreSQL", typescript: "TypeScript", javascript: "JavaScript",
    "next.js": "Next.js", css: "CSS", html: "HTML", fastapi: "FastAPI", "node.js": "Node.js",
    "ui/ux": "UI/UX", "c++": "C++", aws: "AWS", docker: "Docker", "ci/cd": "CI/CD"
  };
  return Object.hasOwn(labels, name) ? labels[name] : name.charAt(0).toUpperCase()+name.slice(1);
}

export type Score = { percent:number; stack:number; role:number; time:number };
export type Slot = { id:number; role_name:string; required_skills:string[]; member:string|null; match:Score|null };
export type Project = {
  id:number; title:string; owner:string; description:string; course_name:string; deadline:string;
  status:"RECRUITING"|"IN_PROGRESS"|"COMPLETED"; availability:string[]; slots:Slot[];
  joined:boolean; leader:boolean; recruiting:boolean;
};
export type Application = {
  id:number; slot_id:number; user_id:number; name:string; message:string;
  kind:"APPLY"|"INVITE"; status:"ACCEPTED"|"PENDING"|"REJECTED"; candidate:Person|null;
};
export type Board = {projects:Project[];requests:Application[]};
export const labels = {RECRUITING:"Rekrutacja",IN_PROGRESS:"W realizacji",COMPLETED:"Zakończony",
  ACCEPTED:"Przyjęte",PENDING:"Oczekujące",REJECTED:"Odrzucone"};
export function dateLabel(date:string) {
  return new Date(date+"T12:00:00").toLocaleDateString("pl-PL",{day:"numeric",month:"short",year:"numeric"});
}
export function fits(p:Project) {
  return Math.max(0,...p.slots.map(s=>s.match?.percent ?? 0));
}
export function openSlots(p:Project) {
  return p.slots.filter(slot=>!slot.member);
}
