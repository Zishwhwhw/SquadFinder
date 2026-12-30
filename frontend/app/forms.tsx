"use client";
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { ArrowRight, Check, Plus, X } from "lucide-react";
import { api, days, roles, techName, times, type Me } from "./api";

export function Modal({ title, children, close }: {title:string; children:ReactNode; close:()=>void}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current!;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return <dialog ref={ref} aria-labelledby="modal-heading" onCancel={close}
    onClick={e=>{ if(e.target === ref.current) close(); }}>
    <article>
      <div className="row spread"><h2 id="modal-heading">{title}</h2>
        <button className="icon" aria-label="Zamknij" onClick={close}><X/></button>
      </div>
      {children}
    </article>
  </dialog>;
}

export function CalendarGrid({ value, set }: {value:string[]; set?:(next:string[])=>void}) {
  return <div className="calendar">
    <span/>{days.map(day=><span key={day}>{day}</span>)}
    {times.map((label, i)=><div className="week" key={label}>
      <span>{label}</span>
      {days.map((day,j)=>{
        const id = (j+1)+"-"+(i+1);
        const active = value.includes(id);
        return <button type="button" disabled={!set} key={id}
          aria-label={day+" "+label} aria-pressed={active}
          onClick={()=>set?.(active ? value.filter(t=>t!==id) : [...value,id])}>
          {active && <Check size={15}/>}
        </button>;
      })}
    </div>)}
  </div>;
}

export function SubmitForm({ children, submit, label }: {
  children:ReactNode; submit:(form:FormData)=>Promise<void>; label:string;
}) {
  const [busy, setBusy] = useState(false);
  const [error,setError] = useState("");
  async function send(e:FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setError("");
    try { await submit(new FormData(e.currentTarget)); }
    catch (err) { setError((err as Error).message); }
    finally { setBusy(false); }
  }
  return <form className="stack" onSubmit={send}>
    {children}
    {error && <p className="error" role="alert">{error}</p>}
    <button className="primary" disabled={busy}>{busy ? "Zapisywanie…" : label}<ArrowRight size={17}/></button>
  </form>;
}

export function Account({ create, done, toggle }: {
  create:boolean; done:(me:Me)=>void; toggle:()=>void;
}) {
  return <SubmitForm label={create?"Utwórz konto":"Zaloguj się"}
    submit={async form=>done(await api<Me>(create?"/register":"/login","POST",Object.fromEntries(form)))}>
    {create && <label>Imię i nazwisko<input name="name" autoComplete="name" minLength={2} maxLength={70} required/></label>}
    <label>Adres e-mail<input name="email" type="email" autoComplete="email" required/></label>
    <label>Hasło<input type="password" autoComplete={create?"new-password":"current-password"}
      name="password" placeholder="Minimum 8 znaków" minLength={8} maxLength={128} required/></label>
    <button type="button" className="link" onClick={toggle}>
      {create?"Masz konto? Zaloguj się":"Nie masz konta? Zarejestruj się"}
    </button>
  </SubmitForm>;
}

export function Profile({ me, done }: {me:Me; done:(me:Me)=>void}) {
  const [availability,setAvailability] = useState(me.availability);
  const [skills,setSkills] = useState(me.skills);
  const [tag,setTag] = useState("");
  const [github,setGithub] = useState(me.github_url);
  const [hint,setHint] = useState("");
  async function importLanguages() {
    const login = github.match(/^https:\/\/github\.com\/([a-zA-Z0-9-]{1,39})\/?$/)?.[1];
    if(!login){setHint("Wpisz adres profilu GitHub.");return;}
    setHint("Pobieranie…");
    try {
      const list = await api<string[]>("/github/languages?login="+encodeURIComponent(login));
      setSkills(old=>{
        const next={...old};
        for(const name of list) {
          if(!Object.hasOwn(next,name)&&Object.keys(next).length<24) next[name]=1;
        }
        return next;
      });
      setHint(list.length?"Sprawdź poziomy zaimportowanych języków przed zapisem.":"Brak języków do dodania.");
    } catch(e){setHint((e as Error).message);}
  }
  function addTag() {
    const key = tag.trim().toLowerCase();
    if (!key || Object.keys(skills).length >= 24) return;
    if (!Object.hasOwn(skills,key)) setSkills({...skills, [key]:3});
    setTag("");
  }
  return <SubmitForm label="Zapisz profil" submit={async form=>{
    if(tag.trim()) throw new Error("Kliknij plus, aby dodać wpisaną technologię.");
    if (!availability.length || !Object.keys(skills).length) throw new Error("Dodaj technologię i zaznacz dostępność.");
    done(await api<Me>("/me","PUT",{...Object.fromEntries(form),availability,skills}));
  }}>
    <label>Imię i nazwisko<input name="name" defaultValue={me.name} required minLength={2} maxLength={70}/></label>
    <div className="pair">
      <label>Kierunek<input name="field" placeholder="Informatyka" defaultValue={me.field} required minLength={2} maxLength={80}/></label>
      <label>Rok studiów<input name="year" type="number" min={1} max={7} defaultValue={me.year} required/></label>
      <label>Główna rola<select name="primary_role" defaultValue={me.primary_role} required>
        <option value="">Wybierz</option>{roles.map(r=><option key={r}>{r}</option>)}
      </select></label>
      <label>Dodatkowa rola<select name="secondary_role" defaultValue={me.secondary_role}>
        <option value="">Brak</option>{roles.map(r=><option key={r}>{r}</option>)}
      </select></label>
    </div>
    <div>
      <label htmlFor="skill">Technologie i poziom od 1 do 5</label>
      <div className="row"><input id="skill" placeholder="np. Python" maxLength={32}
        value={tag} onChange={e=>setTag(e.target.value)}
        onKeyDown={e=>{if(e.key==="Enter"){e.preventDefault();addTag();}}}/>
        <button type="button" aria-label="Dodaj technologię" onClick={addTag}><Plus size={18}/></button>
      </div>
      {Object.entries(skills).map(([skill,level])=><div className="row skill" key={skill}>
        <strong>{techName(skill)}</strong>
        <input aria-label={"Poziom "+skill} type="range" min="1" max="5" value={level}
          onChange={e=>setSkills({...skills,[skill]:Number(e.target.value)})}/>
        {level}
        <button type="button" aria-label={"Usuń "+skill} className="icon" onClick={()=>{
          const next={...skills}; delete next[skill]; setSkills(next);
        }}><X size={15}/></button>
      </div>)}
    </div>
    <div><strong>Dostępność w tygodniu</strong><CalendarGrid value={availability} set={setAvailability}/></div>
    <label>O mnie<textarea name="bio" maxLength={500} defaultValue={me.bio}/></label>
    <label>GitHub<input type="url" name="github_url" placeholder="https://github.com/login" value={github} onChange={e=>setGithub(e.target.value)}/></label>
    <button type="button" onClick={importLanguages}>Dodaj języki z publicznych repozytoriów</button>
    {hint&&<p role="status">{hint}</p>}
    <label>Telegram<input name="telegram_handle" placeholder="@login" defaultValue={me.telegram_handle}/></label>
  </SubmitForm>;
}
