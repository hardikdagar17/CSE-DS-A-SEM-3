import React,{createContext,useContext,useState,useEffect} from 'react';
import {initialElections,initialCandidates,initialVoters} from './data';
import {hindi} from './translations';
const Context=createContext(null);
function read(key,fallback){try{return JSON.parse(localStorage.getItem('vs-'+key)) ?? fallback}catch{return fallback}}
export function AppProvider({children}){
 const [elections,setElections]=useState(()=>read('elections',initialElections));
 const [candidates,setCandidates]=useState(()=>read('candidates',initialCandidates));
 const [voters,setVoters]=useState(()=>read('voters',initialVoters));
 const [user,setUser]=useState(()=>{try{return JSON.parse(sessionStorage.getItem('vs-session-user'))||read('user',null)}catch{return read('user',null)}});
 const [receipts,setReceipts]=useState(()=>read('receipts',[]));
 const [adminActivity,setAdminActivity]=useState(()=>read('adminActivity',[]));
 const [language,setLanguage]=useState(()=>read('language','en'));
 const [large,setLarge]=useState(()=>read('large',false));
 useEffect(()=>{Object.entries({elections,candidates,voters,user:user?.sessionOnly?null:user,receipts,adminActivity,language,large}).forEach(([k,v])=>localStorage.setItem('vs-'+k,JSON.stringify(v))); if(user?.sessionOnly)sessionStorage.setItem('vs-session-user',JSON.stringify(user));else sessionStorage.removeItem('vs-session-user'); document.documentElement.lang=language; document.documentElement.classList.toggle('large-text',large)},[elections,candidates,voters,user,receipts,adminActivity,language,large]);
 const logAdmin=action=>setAdminActivity(a=>[{action,time:new Date().toISOString()},...a].slice(0,30));
 const t=(en,hi)=>language==='hi'?(hi||hindi[en]||en):en;
 return <Context.Provider value={{elections,setElections,candidates,setCandidates,voters,setVoters,user,setUser,receipts,setReceipts,adminActivity,logAdmin,language,setLanguage,large,setLarge,t}}>{children}</Context.Provider>
}
export const useApp=()=>useContext(Context);
