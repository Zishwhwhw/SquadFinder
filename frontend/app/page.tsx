"use client";
import { useState } from "react";
import type { Me } from "./api";
import { Account, Profile } from "./forms";

export default function Home() {
  const [me, setMe] = useState<Me|null>(null);
  const [create, setCreate] = useState(true);
  return <main className="intro">
    <h1>SquadFinder</h1>
    {me ? <Profile me={me} done={setMe}/> :
      <Account create={create} toggle={()=>setCreate(!create)} done={setMe}/>}
  </main>;
}
