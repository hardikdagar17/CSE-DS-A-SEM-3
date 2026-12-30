import React,{useState,useEffect,useRef} from 'react';
import {Link,NavLink,Outlet,useLocation} from 'react-router-dom';
import {Vote,Menu,X,Accessibility,HelpCircle,UserRound,MessageCircle,Send,ArrowUpRight} from 'lucide-react';
import {useApp} from './context';
export function Brand(){return <Link to="/" className="brand"><span className="brand-mark"><Vote size={29} strokeWidth={1.7}/></span><span><strong>VoteSmart</strong><small>A Digital Initiative for Transparent Democracy</small></span></Link>}
const links=[['/','Home','होम'],['/about','About Us','हमारे बारे में'],['/elections','Elections','चुनाव'],['/how-it-works','How It Works','प्रक्रिया'],['/results','Results','परिणाम'],['/contact','Contact Us','संपर्क']];
export function Layout(){
 const {language,setLanguage,large,setLarge,t,user}=useApp();
 const [menu,setMenu]=useState(false),[access,setAccess]=useState(false),[chat,setChat]=useState(false),[message,setMessage]=useState(''),[messages,setMessages]=useState([]);
 const location=useLocation();
 function ask(q){if(!q.trim())return;const s=q.toLowerCase();const answer=/schedule|date|when/.test(s)?'Open Elections to see the demonstration schedules.':/eligib|verify|otp/.test(s)?'The Profile and verification pages show simulated eligibility. No identity checks take place.':/manifesto|candidate/.test(s)?'Open an election to read each candidate’s profile and manifesto equally.':/vote|participat|voting/.test(s)?'Choose an active demonstration election, review one candidate, then confirm your simulated submission.':'I can help with schedules, eligibility, manifestos and voting instructions.';setMessages(m=>[...m,{q,a:answer}]);setMessage('')}
 return <><a className="skip" href="#main">Skip to content</a>
 <div className="utility"><div className="container utility-inner"><span className="utility-label"><i/> Independent democracy demonstration</span><div className="utility-actions"><button onClick={()=>setLanguage(language==='en'?'hi':'en')}>{language==='en'?'English / हिन्दी':'हिन्दी / English'}</button><div className="relative"><button onClick={()=>setAccess(!access)} aria-expanded={access}><Accessibility size={15}/> <span>Accessibility</span></button>{access&&<div className="popover"><button onClick={()=>setLarge(!large)}>{large?'Standard text size':'Increase text size'}</button></div>}</div><button onClick={()=>setChat(true)}><HelpCircle size={15}/> <span>Help & Support</span></button></div></div></div>
 <header><div className="container header-inner"><Brand/><button className="mobile-toggle" onClick={()=>setMenu(!menu)} aria-label="Toggle navigation">{menu?<X/>:<Menu/>}</button><nav className={menu?'nav open':'nav'}>{links.map(([path,en,hi])=><NavLink key={path} to={path} end={path==='/'} onClick={()=>setMenu(false)}>{t(en,hi)}</NavLink>)}<Link className="portal" to={user?'/dashboard':'/login'} onClick={()=>setMenu(false)}><UserRound size={17}/>{t('Citizen Portal','नागरिक पोर्टल')}</Link></nav></div></header>
 <main id="main" key={location.pathname}><Outlet/></main>
 <footer><div className="container footer-grid"><div><Brand/><p>An independent frontend demonstration of accessible election participation.</p></div><div><h4>Explore</h4><Link to="/elections">Elections</Link><Link to="/results">Results</Link><Link to="/how-it-works">How It Works</Link></div><div><h4>Citizen services</h4><Link to="/dashboard">Dashboard</Link><Link to="/profile">Profile</Link><Link to="/verification">Verification</Link><Link to="/verify-ballot">Ballot receipt lookup</Link></div><div><h4>Information</h4><Link to="/about">About Us</Link><Link to="/contact">Contact Us</Link><Link to="/admin">Demo administration</Link></div></div><div className="container footer-bottom">© VoteSmart · Independent demonstration. No affiliation with the Government of India or Election Commission of India.</div></footer>
 <button className="chat-trigger" onClick={()=>setChat(!chat)} aria-label="Election assistant">{chat?<X size={20}/>:<MessageCircle size={20}/>}<span>Election Assistant</span></button>
 {chat&&<aside className="chat-panel" aria-label="Election assistant"><div className="chat-head"><strong>Election Assistant</strong><button onClick={()=>setChat(false)} aria-label="Close assistant"><X size={18}/></button></div><div className="chat-body"><p>Ask about this demonstration platform.</p>{['How do I vote?','Election schedules','Eligibility requirements','Understanding manifestos'].map(q=><button className="chip" key={q} onClick={()=>ask(q)}>{q}</button>)}{messages.map((m,i)=><div className="chat-message" key={i}><b>{m.q}</b><p>{m.a}</p></div>)}</div><form onSubmit={e=>{e.preventDefault();ask(message)}}><input aria-label="Ask a question" value={message} onChange={e=>setMessage(e.target.value)} placeholder="Ask a question"/><button aria-label="Send"><Send size={17}/></button></form></aside>}
 </>
}
export function Page({title,subtitle,children}){const {t}=useApp();return <div className="container page"><div className="breadcrumb"><Link to="/">{t('Home')}</Link><ArrowUpRight size={13}/> {t(title)}</div><h1>{t(title)}</h1>{subtitle&&<p className="lead">{subtitle}</p>}{children}</div>}
export function Tr({children}){const {t}=useApp();return t(children)}
export function Overlay({children,onClose}){
 const ref=useRef(null),close=useRef(onClose);close.current=onClose;
 useEffect(()=>{
  const previous=document.activeElement,root=ref.current;
  const focusable=()=>[...root.querySelectorAll('button:not(:disabled),input:not(:disabled),select:not(:disabled),a[href]')];
  focusable()[0]?.focus();
  function key(e){if(e.key==='Escape'){e.preventDefault();close.current()}if(e.key==='Tab'){const items=focusable(),first=items[0],last=items[items.length-1];if(e.shiftKey&&document.activeElement===first){e.preventDefault();last?.focus()}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first?.focus()}}}
  document.addEventListener('keydown',key);return()=>{document.removeEventListener('keydown',key);previous?.focus()};
 },[]);
 return <div className="overlay" ref={ref}>{children}</div>
}
