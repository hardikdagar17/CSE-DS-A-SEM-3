import React,{lazy,Suspense} from 'react';
import {createRoot} from 'react-dom/client';
import {BrowserRouter,Routes,Route,Link} from 'react-router-dom';
import {AppProvider} from './context';
import {Layout,Page} from './layout';
import {Home} from './home';
import {Elections,Details,Auth,Dashboard,Voting,Receipt,Profile,BallotVerification} from './citizen';
const adminPage=name=>{
 const Component=lazy(()=>import('./admin').then(m=>({default:m[name]})));
 return props=><Suspense fallback={<p className="panel">Loading demonstration view…</p>}><Component {...props}/></Suspense>;
};
const AdminLayout=adminPage('AdminLayout'),Stats=adminPage('Stats'),Results=adminPage('Results'),Tracking=adminPage('Tracking'),ManageElections=adminPage('ManageElections'),ManageCandidates=adminPage('ManageCandidates'),Voters=adminPage('Voters');
import './style.css';
function Information({kind}){
 const content={
 about:['About VoteSmart','VoteSmart is an independent demonstration of accessible digital election participation. It has no affiliation with the Government of India or the Election Commission of India.'],
 how:['How It Works','Create a demo profile, review simulated eligibility, explore candidate profiles and confirm a demonstration ballot.'],
 contact:['Contact Us','For help with this demonstration, use the Election Assistant available throughout the portal. No messages are sent to an external support service.']
 };
 const [title,desc]=content[kind];return <Page title={title} subtitle={desc}><div className="panel"><h2>{kind==='how'?'Participation steps':'Explore citizen services'}</h2><p>All information and interactions on this site are for demonstration purposes.</p><Link className="btn primary" to={kind==='how'?'/register':'/elections'}>{kind==='how'?'Create demo profile':'Explore elections'}</Link></div></Page>
}
createRoot(document.getElementById('root')).render(<BrowserRouter><AppProvider><Routes><Route element={<Layout/>}><Route index element={<Home/>}/><Route path="about" element={<Information kind="about"/>}/><Route path="how-it-works" element={<Information kind="how"/>}/><Route path="contact" element={<Information kind="contact"/>}/><Route path="login" element={<Auth/>}/><Route path="register" element={<Auth register/>}/><Route path="dashboard" element={<Dashboard/>}/><Route path="elections" element={<Elections/>}/><Route path="elections/:id" element={<Details/>}/><Route path="vote/:id" element={<Voting/>}/><Route path="receipt/:id" element={<Receipt/>}/><Route path="results" element={<Results/>}/><Route path="tracking" element={<Tracking/>}/><Route path="profile" element={<Profile/>}/><Route path="verify-ballot" element={<BallotVerification/>}/><Route path="verification" element={<Profile verify/>}/><Route path="admin" element={<AdminLayout/>}><Route index element={<Stats/>}/><Route path="elections" element={<ManageElections/>}/><Route path="candidates" element={<ManageCandidates/>}/><Route path="voters" element={<Voters/>}/></Route><Route path="*" element={<Page title="Page not found"><Link to="/">Return home</Link></Page>}/></Route></Routes></AppProvider></BrowserRouter>);
