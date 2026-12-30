"use client";
import { useEffect, useRef, useState } from "react";
import {
  ArrowUpRight, ArrowRight, AudioLines, BookOpen, Boxes, CalendarDays, Check,
  Compass, Filter, GraduationCap, Inbox, Layers, Leaf, LogOut, Map, MessagesSquare,
  Plus, RefreshCw, Search, Send, Sparkles, Users, UserRound, X
} from "lucide-react";
import { api, dateLabel, fits, labels, openSlots, roles, techName, type Board, type Me, type Project } from "./api";
import { Account, Modal, Profile } from "./forms";
import { ProjectForm, Team } from "./team";

const tabs = ["Odkrywaj","Moje zespoły","Zgłoszenia"];
const icons = [Compass,Users,Inbox];
const marks = [Layers, Map, Sparkles, BookOpen, Leaf, AudioLines, Boxes];
type Panel="login"|"register"|"profile"|"new"|"project"|"edit"|null;

function Tile({ project:p, open, inbox }: {project:Project;open:()=>void;inbox?:string}) {
  const Mark=marks[p.id%marks.length];
  const slots=openSlots(p);
  const stack=Array.from(new Set(slots.flatMap(s=>s.required_skills)));
  return <button className="card" onClick={open}>
    <span className="row spread">
      <span className={"stamp tone"+p.id%6}><Mark size={26} strokeWidth={1.8}/></span>
      {inbox?<span className="badge">{inbox}</span>:p.joined?
        <span className="badge"><Check size={14}/>{p.leader?"Lider":"Członek"}</span>:
        p.recruiting&&slots.some(s=>s.match)?<span className="badge"><Sparkles size={14}/>{fits(p)}% dopasowania</span>:
        <span className="caption">{p.recruiting?"Wolne miejsca "+slots.length+" / "+p.slots.length:labels[p.status]}</span>}
    </span>
    <span className="cardName">{p.title}</span>
    <span className="course">{p.course_name}</span>
    <span className="desc">{p.description}</span>
    <span className="tags">{stack.slice(0,4).map(s=><span key={s}>{techName(s)}</span>)}
      {stack.length>4&&<span>+{stack.length-4}</span>}</span>
    <span className="bottom row spread">
      <span><span className="row"><Users size={15}/>{p.recruiting?slots.map(s=>s.role_name).join(" · "):labels[p.status]}</span>
        <span className="row"><CalendarDays size={15}/>{dateLabel(p.deadline)}</span></span>
      <ArrowUpRight size={20}/>
    </span>
  </button>;
}

function Telegram({me,refresh}:{me:Me;refresh:()=>void}) {
  const [url,setUrl]=useState("");
  const [error,setError]=useState("");
  async function connect(){
    try {
      if(me.telegram_connected){ await api("/telegram/link","DELETE"); setUrl("");refresh(); }
      else { const result=await api<{url:string}>("/telegram/link","POST");setUrl(result.url); }
    } catch(e){setError((e as Error).message);}
  }
  return <div className="stack">
    <button onClick={connect}><Send size={16}/>{me.telegram_connected?"Odłącz Telegram":"Połącz powiadomienia Telegram"}</button>
    {url&&<a href={url} target="_blank" rel="noreferrer">Otwórz bota i kliknij Start w ciągu 5 minut</a>}
    {error&&<p role="alert">{error}</p>}
  </div>;
}

export default function Home() {
  const [board,setBoard]=useState<Board>({projects:[],requests:[]});
  const [me,setMe]=useState<Me|null>(null);
  const [panel,setPanel]=useState<Panel>(null);
  const [selected,select]=useState<number>();
  const [tab,setTab]=useState(0);
  const [query,search]=useState("");
  const [role,setRole]=useState("");
  const [sort,setSort]=useState("match");
  const [error,setError]=useState("");
  const [ready,setReady]=useState(false);
  const generation=useRef(0);

  async function load() {
    const id=++generation.current;
    try {
      const [data,session]=await Promise.all([api<Board>("/board"),api<Me|null>("/session")]);
      if(id!==generation.current)return;
      setBoard(data);setMe(session);setError("");setReady(true);
      if(!session){ setTab(0); setPanel(old=>old==="profile"||old==="edit"||old==="new"?null:old); }
    } catch(e) { if(id===generation.current)setError((e as Error).message); }
  }
  useEffect(()=>{
    void load();
    const update=()=>{if(document.visibilityState==="visible") void load();};
    const timer=setInterval(update,30000);
    window.addEventListener("focus",update);
    return ()=>{clearInterval(timer);window.removeEventListener("focus",update);};
  },[]);
  function reset(){search("");setRole("");setSort("match");}
  function navigate(i:number) {
    if(i&&!me){setPanel("login");return;}
    setTab(i);reset();
  }
  function signed(user:Me) {
    setMe(user);setPanel(user.primary_role?null:"profile");void load();
  }
  async function logout() {
    try {
      await api("/logout","POST");
      setBoard({projects:[],requests:[]});setPanel(null);setMe(null);navigate(0);await load();
    } catch(e){setError((e as Error).message);}
  }
  function openProject(id?:number) {
    select(id);setPanel(id?"project":null);
  }
  const active=board.projects.find(p=>p.id===selected);
  const requests=(p:Project)=>board.requests.filter(a=>p.slots.some(s=>s.id===a.slot_id));
  const pending=(p:Project)=>requests(p).filter(a=>a.status==="PENDING"&&(p.leader?a.kind==="APPLY":a.kind==="INVITE"));
  const count=board.projects.reduce((n,p)=>n+pending(p).length,0);
  const visible=board.projects.filter(p=>{
    if(tab===0?!p.recruiting:tab===1?!p.joined:!requests(p).length)return false;
    const slots=openSlots(p);
    if(role&&(!p.recruiting||!slots.some(s=>s.role_name===role)))return false;
    return [p.title,p.course_name,p.description,...p.slots.flatMap(s=>[s.role_name,...s.required_skills])]
      .join(" ").toLowerCase().includes(query.trim().toLowerCase());
  }).sort((a,b)=>{
    if(tab===2&&pending(b).length!==pending(a).length)return pending(b).length-pending(a).length;
    if(sort==="date")return a.deadline.localeCompare(b.deadline);
    return (sort==="match"?fits(b)-fits(a):0)||b.id-a.id;
  });
  const title=panel==="login"?"Zaloguj się":panel==="register"?"Utwórz konto":
    panel==="profile"?"Twój profil":panel==="new"?"Nowy projekt":panel==="edit"?"Edytuj projekt":active?.title;
  return <>
    <header><div className="wrap bar">
      <button className="brand" onClick={()=>navigate(0)}><span><Layers size={23}/></span>SquadFinder</button>
      <nav>{tabs.map((name,i)=>{
        const Icon=icons[i];
        return <button key={i} aria-current={tab===i?"page":undefined} onClick={()=>navigate(i)}>
          <Icon size={17}/>{name}{i===2&&count>0&&<b>{count}</b>}
        </button>;
      })}</nav>
      {me?<button className="profile" onClick={()=>setPanel("profile")}>
        <span>{me.name.split(" ").slice(0,2).map(w=>w.charAt(0)).join("")}</span>
        <strong>{me.name.split(" ")[0]}</strong><UserRound size={16}/>
      </button>:<button className="signin" onClick={()=>setPanel("login")}>Zaloguj się <ArrowRight size={16}/></button>}
    </div></header>
    <main className="wrap">
      <section className="hero">
        <div className="art" aria-hidden="true">
          <div className="orbit o1"/><div className="orbit o2"/><div className="orbit o3"/>
          <span className="float f1"><GraduationCap/></span><span className="float f2"><MessagesSquare/></span>
          <span className="float f3"><Users/></span>
        </div>
        <div className="heroText">
          <span className="eyebrow"><span/>SQUADFINDER &nbsp;/&nbsp; {tabs[tab].toUpperCase()}</span>
          <h1>{["Znajdź swój zespół","Moje zespoły","Zgłoszenia i zaproszenia"][tab]}</h1>
          <p>{["Odkrywaj projekty pasujące do Twoich umiejętności i planu zajęć.",
            "Zarządzaj rekrutacją i rozmawiaj z zespołem.",
            "Sprawdź odpowiedzi i zdecyduj, z kim chcesz pracować."][tab]}</p>
          <button onClick={()=>setPanel(!me?"register":me.primary_role?"new":"profile")}><Plus size={18}/>Utwórz projekt</button>
        </div>
      </section>
      {error&&<div className="row error" role="alert">{error}<button onClick={load}>Ponów</button></div>}
      {me&&!me.primary_role&&<button className="notice" onClick={()=>setPanel("profile")}>Uzupełnij profil, aby zobaczyć dopasowanie <ArrowRight size={16}/></button>}
      <div className="toolbar">
        <label className="search"><Search size={19}/><input aria-label="Szukaj" placeholder="Szukaj projektu, przedmiotu lub technologii" value={query} onChange={e=>search(e.target.value)}/>
          {query&&<button className="icon" aria-label="Wyczyść" onClick={()=>search("")}><X size={15}/></button>}</label>
        <label className="filter"><Filter size={16}/><select aria-label="Filtruj role" value={role} onChange={e=>setRole(e.target.value)}>
          <option value="">Wszystkie role</option>{roles.map(r=><option key={r}>{r}</option>)}
        </select></label>
        <select aria-label="Sortowanie" value={sort} onChange={e=>setSort(e.target.value)}>
          <option value="match">{me?.primary_role?"Najlepsze dopasowanie":"Najnowsze"}</option>
          {me?.primary_role&&<option value="new">Najnowsze</option>}<option value="date">Najbliższy termin</option>
        </select>
      </div>
      <div className="row spread heading">
        <h2>{["Otwarte projekty","Twoje projekty","Aktywność"][tab]} <small>{visible.length}</small></h2>
        <button className="icon" aria-label="Odśwież" onClick={load}><RefreshCw size={17}/></button>
      </div>
      <section className="cards">
        {visible.map(p=><Tile project={p} key={p.id} open={()=>openProject(p.id)}
          inbox={tab===2?(pending(p).length?"Wymaga odpowiedzi":labels[requests(p)[0].status]):undefined}/>)}
      </section>
      {!visible.length&&!error&&<div className="empty">
        <Compass size={32}/><h3>{!ready?"Ładowanie projektów…":role||query?"Brak wyników":
          ["Nie ma jeszcze otwartych projektów","Nie należysz jeszcze do zespołu","Nie masz jeszcze zgłoszeń"][tab]}</h3>
        {ready&&(role||query?<button onClick={reset}>Wyczyść filtry</button>:tab>0?
          <button onClick={()=>navigate(0)}>Przeglądaj projekty</button>:
          <p>Utwórz pierwszy projekt i zaproś osoby z uczelni.</p>)}
      </div>}
    </main>
    {panel&&<Modal title={title??"Projekt niedostępny"} close={()=>setPanel(null)} key={panel}>
      {(panel==="login"||panel==="register")&&<Account create={panel==="register"} done={signed} toggle={()=>setPanel(panel==="login"?"register":"login")}/>}
      {panel==="profile"&&me&&<>
        <Profile me={me} done={signed}/>
        <Telegram me={me} refresh={load}/>
        <button className="link" onClick={logout}><LogOut size={16}/> Wyloguj się</button>
      </>}
      {(panel==="new"||panel==="edit"&&active)&&me&&<ProjectForm project={panel==="edit"?active:undefined} me={me}
        done={async id=>{navigate(1); setPanel(null);await load();openProject(id);}}/>}
      {panel==="project"&&active&&<Team project={active} requests={requests(active)} me={me}
        edit={()=>setPanel("edit")} login={()=>setPanel(me?"profile":"login")} refresh={load}/>}
    </Modal>}
  </>;
}
