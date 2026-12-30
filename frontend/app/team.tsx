"use client";
import { useEffect, useRef, useState } from "react";
import { Check, ExternalLink, Plus, Send, Trash2, Users, X } from "lucide-react";
import { api, dateLabel, labels, roles, techName, type Application, type Me, type Person, type Project, type Score } from "./api";
import { CalendarGrid, SubmitForm } from "./forms";

export function ProjectForm({ me, project:p, done }: {me:Me;project?:Project;done:(id?:number)=>void}) {
  const [availability,setAvailability]=useState(p?.availability ?? me.availability);
  const [rows,setRows]=useState([0]);
  const index=useRef(1);
  const [error,setError]=useState("");
  async function remove() {
    if(!p || !confirm("Usunąć ten projekt?")) return;
    try { await api("/projects/"+p.id,"DELETE"); done(); }
    catch(e){setError((e as Error).message);}
  }
  return <SubmitForm label={p?"Zapisz zmiany":"Opublikuj projekt"} submit={async form=>{
    if(!availability.length) throw new Error("Wybierz przynajmniej jeden wspólny termin.");
    const slots=rows.map(k=>({role_name:form.get("role"+k),
      required_skills:String(form.get("skills"+k)).split(",").map(s=>s.trim()).filter(Boolean)}));
    const data={ title:form.get("title"), description:form.get("description"),
      course_name:form.get("course_name"), deadline:form.get("deadline"), availability,
      ...(p ? {status:form.get("status")} : {slots}) };
    const saved=await api<Project>(p?"/projects/"+p.id:"/projects",p?"PUT":"POST",data);
    done(saved.id);
  }}>
    <label>Nazwa projektu<input required minLength={3} maxLength={85} name="title" defaultValue={p?.title}/></label>
    <div className="pair">
      <label>Przedmiot lub wydarzenie<input required minLength={2} maxLength={80} name="course_name" defaultValue={p?.course_name}/></label>
      <label>Termin oddania<input type="date" name="deadline" required defaultValue={p?.deadline}/></label>
    </div>
    <label>Opis<textarea required minLength={10} maxLength={1300} name="description" defaultValue={p?.description}/></label>
    {p?<label>Status<select name="status" defaultValue={p.status}>
      {(["RECRUITING","IN_PROGRESS","COMPLETED"] as const).map(s=><option key={s} value={s}>{labels[s]}</option>)}
    </select><small>Zamknięcie rekrutacji odrzuci oczekujące zgłoszenia i zaproszenia.</small></label>:<>
      <strong>Otwarte miejsca w zespole</strong>
      {rows.map(k=><div className="row" key={k}>
        <select aria-label="Rola" name={"role"+k} required defaultValue="">
          <option value="">Rola</option>{roles.map(r=><option key={r}>{r}</option>)}
        </select>
        <input aria-label="Wymagane technologie" placeholder="React, SQL" name={"skills"+k} required/>
        {rows.length>1&&<button type="button" className="icon" aria-label="Usuń miejsce" onClick={()=>setRows(rows.filter(i=>i!==k))}><X/></button>}
      </div>)}
      {rows.length<10&&<button type="button" onClick={()=>setRows([...rows,index.current++])}><Plus size={16}/> Dodaj miejsce</button>}
    </>}
    <div><strong>Wspólne terminy</strong><CalendarGrid value={availability} set={setAvailability}/></div>
    {p&&<button type="button" onClick={remove} className="link danger"><Trash2 size={16}/> Usuń projekt</button>}
    {error&&<p role="alert" className="error">{error}</p>}
  </SubmitForm>;
}

function Chat({ pid, me }: {pid:number;me:Me}) {
  type Msg={id:number;name:string;sender_id:number;text:string;created_at:string};
  const socket=useRef<WebSocket|null>(null);
  const pane=useRef<HTMLDivElement>(null);
  const [messages,setMessages]=useState<Msg[]>([]);
  const [state,setState]=useState("Łączenie…");
  const [attempt,setAttempt]=useState(0);
  useEffect(()=>{
    const ws=new WebSocket((location.protocol==="https:"?"wss://":"ws://")+location.host+"/api/projects/"+pid+"/chat");
    socket.current=ws;
    ws.onopen=()=>setState("");
    ws.onclose=()=>setState("Rozłączono");
    ws.onmessage=e=>{
      const list:Msg[]=JSON.parse(e.data);
      setMessages(old=>Array.from(new Map([...old,...list].map(m=>[m.id,m])).values())
        .sort((a,b)=>a.id-b.id).slice(-100));
    };
    return ()=>{ws.onclose=null; ws.close();};
  },[pid,attempt]);
  useEffect(()=>{ if(pane.current) pane.current.scrollTop=pane.current.scrollHeight; },[messages]);
  return <section className="stack">
    <h3>Czat zespołu</h3>
    <div className="messages" ref={pane} role="log">
      {!messages.length&&!state&&<p>Napisz pierwszą wiadomość.</p>}
      {messages.map(m=><div key={m.id} className={m.sender_id===me.id?"mine":""}>
        <small>{m.name} · {new Date(m.created_at).toLocaleTimeString("pl-PL",{hour:"2-digit",minute:"2-digit"})}</small>
        <p>{m.text}</p>
      </div>)}
    </div>
    {state ? <div>{state} {state==="Rozłączono"&&<button onClick={()=>{setState("Łączenie…");setAttempt(attempt+1);}}>Połącz ponownie</button>}</div> :
      <form className="row" onSubmit={e=>{
        e.preventDefault();
        const text=String(new FormData(e.currentTarget).get("message")).trim();
        if(text && socket.current?.readyState===WebSocket.OPEN) {
          socket.current.send(text); e.currentTarget.reset();
        }
      }}>
        <input name="message" aria-label="Wiadomość" placeholder="Napisz wiadomość…" required maxLength={1500}/>
        <button className="primary" aria-label="Wyślij"><Send size={18}/></button>
      </form>}
  </section>;
}

function PersonDetails({person:p}:{person:Person}) {
  return <details>
    <summary>{p.name} · {p.primary_role}</summary>
    <p>{p.field}, rok {p.year} · {p.secondary_role}</p>
    <p>{p.bio}</p>
    <p>{Object.entries(p.skills).map(([k,v])=>techName(k)+" "+v+"/5").join(", ")}</p>
    {p.github_url&&<a href={p.github_url} target="_blank" rel="noreferrer">GitHub <ExternalLink size={14}/></a>}
    <CalendarGrid value={p.availability}/>
  </details>;
}

function Breakdown({score:s}:{score:Score}) {
  return <small className="breakdown">{s.percent}% dopasowania · technologie {Math.round(s.stack*50)}/50 · rola {s.role*30}/30 · czas {Math.round(s.time*20)}/20</small>;
}

export function Team({ project:p, requests, me, refresh, edit, login }: {
  project:Project;requests:Application[];me:Me|null;refresh:()=>Promise<void>;edit:()=>void;login:()=>void;
}) {
  type Suggestion={candidate:Person;match:Score};
  const [rank,setRank]=useState<{id:number;rows:Suggestion[]}|null>(null);
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);
  async function action(path:string,data?:unknown,sid?:number) {
    if(busy) return;
    setError(""); setBusy(true);
    try {
      if(sid) {
        setRank(rank?.id===sid?null:{id:sid,rows:await api<Suggestion[]>(path)});
      } else {
        await api(path,"POST",data);
        setRank(null);
        await refresh();
      }
    } catch(e) {setError((e as Error).message);}
    finally {setBusy(false);}
  }
  return <div className="stack">
    <p>{p.course_name} · {dateLabel(p.deadline)}</p>
    <p className="copy">{p.description}</p>
    <div className="row spread"><strong>Lider · {p.owner}</strong>{p.leader&&<button onClick={edit}>Edytuj</button>}</div>
    <details><summary>Dostępność zespołu</summary><CalendarGrid value={p.availability}/></details>
    {p.joined && me && <Chat pid={p.id} me={me}/>}
    <h3>Skład zespołu</h3>
    {p.slots.map(s=>{
      const rows=requests.filter(r=>r.slot_id===s.id);
      const path="/slots/"+s.id;
      const open=p.recruiting&&!s.member;
      return <section className="slot" key={s.id}>
        <div className="row spread"><strong>{s.role_name}</strong><span>{s.member ?? (open?"Wolne":"Zamknięte")}</span></div>
        <p>{s.required_skills.map(techName).join(", ")}</p>
        {s.match && <Breakdown score={s.match}/>}
        {open&&!p.joined&&!rows.length&&<button className="primary" disabled={busy}
          onClick={()=>me?.primary_role?action(path+"/requests",{}):login()}>
          {me?"Zgłoś się":"Zaloguj się, aby dołączyć"}</button>}
        {rows.map(r=>{
          const canAnswer=r.status==="PENDING" && open && (r.kind==="APPLY"?p.leader:me?.id===r.user_id);
          return <div className="request" key={r.id}>
            <small>{r.kind==="APPLY"?"Zgłoszenie":"Zaproszenie"} · {labels[r.status]}</small>
            {r.candidate&&<PersonDetails person={r.candidate}/>}
            {r.message&&<p>{r.message}</p>}
            {canAnswer&&<div className="row">
              <button className="primary" disabled={busy} onClick={()=>action("/requests/"+r.id+"/decision",{accept:true})}><Check size={16}/> Przyjmij</button>
              <button disabled={busy} onClick={()=>action("/requests/"+r.id+"/decision",{accept:false})}>Odrzuć</button>
            </div>}
          </div>;
        })}
        {p.leader&&open&&<button disabled={busy} onClick={()=>action(path+"/ranking",undefined,s.id)}>
          <Users size={16}/>{rank?.id===s.id?"Ukryj ranking":"Ranking kandydatów"}</button>}
        {p.leader&&open&&rank?.id===s.id&&<>
          {!rank.rows.length&&<p>Brak kolejnych kandydatów.</p>}
          {rank.rows.map(row=><div className="request" key={row.candidate.id}>
            <PersonDetails person={row.candidate}/><Breakdown score={row.match}/>
            <button disabled={busy} onClick={()=>action(path+"/requests",{candidate_id:row.candidate.id})}>Zaproś</button>
          </div>)}
        </>}
      </section>;
    })}
    {error&&<p role="alert" className="error">{error}</p>}
  </div>;
}
