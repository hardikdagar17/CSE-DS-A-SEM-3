export const initialElections = [
 {id:'1', title:'Student Council Election 2026', category:'Campus Governance', status:'Active', start:'2026-12-18', end:'2026-12-28', description:'Elect student representatives for the upcoming academic council term.', eligible:2400, votes:1548},
 {id:'2', title:'Community Welfare Council', category:'Community Governance', status:'Active', start:'2026-12-20', end:'2026-12-30', description:'Choose representatives for local community welfare initiatives.', eligible:3600, votes:2016},
 {id:'3', title:'Youth Advisory Council', category:'Youth Participation', status:'Upcoming', start:'2027-01-05', end:'2027-01-15', description:'Select members for the youth advisory forum demonstration.', eligible:1800, votes:0},
 {id:'4', title:'Library Committee Election', category:'Campus Governance', status:'Completed', start:'2026-11-02', end:'2026-11-12', description:'Representation for the library services committee.', eligible:1200, votes:864}
];
export const initialCandidates = initialElections.flatMap(e => ['Aarav Mehta','Ananya Rao','Kabir Sharma'].map((name,i)=>({id:e.id+'-'+i,electionId:e.id,name,description:['Community volunteer and student representative.','Education advocate with committee experience.','Public engagement volunteer and organizer.'][i],manifesto:['Improve access to shared resources and feedback channels.','Support inclusive participation and regular consultations.','Publish activity updates and improve community services.'][i]})));
export const initialVoters = [
 {id:'VS1001',name:'Riya Kapoor',email:'riya@example.test',verified:true},
 {id:'VS1002',name:'Dev Shah',email:'dev@example.test',verified:false},
 {id:'VS1003',name:'Meera Joshi',email:'meera@example.test',verified:true}
];
export const formatDate = s => s ? new Date(s+'T12:00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'}) : '—';
