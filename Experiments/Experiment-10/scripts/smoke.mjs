import {createServer} from 'vite';
import React from 'react';
import {renderToString} from 'react-dom/server';
import {MemoryRouter,Routes,Route} from 'react-router-dom';
// React Router uses layout effects in the browser. They are expected in this render-only test.
const originalError=console.error;
console.error=(...args)=>{if(!String(args[0]).startsWith('Warning: useLayoutEffect does nothing on the server'))originalError(...args)};
const server=await createServer({server:{middlewareMode:true},appType:'custom'});
try{
 const {AppProvider}=await server.ssrLoadModule('/src/context.jsx');
 const {Layout}=await server.ssrLoadModule('/src/layout.jsx');
 const {Home}=await server.ssrLoadModule('/src/home.jsx');
 const c=await server.ssrLoadModule('/src/citizen.jsx');
 const a=await server.ssrLoadModule('/src/admin.jsx');
 const routes=[['/',Home],['/login',c.Auth],['/register',()=>React.createElement(c.Auth,{register:true})],['/dashboard',c.Dashboard],['/elections',c.Elections],['/elections/1',c.Details],['/vote/1',c.Voting],['/receipt/test',c.Receipt],['/profile',c.Profile],['/verification',()=>React.createElement(c.Profile,{verify:true})],['/results',a.Results],['/tracking',a.Tracking],['/admin',a.Stats],['/admin/elections',a.ManageElections],['/admin/candidates',a.ManageCandidates],['/admin/voters',a.Voters]];
 for(const [path,Component] of routes){
  const routePath=path.replace(/\/(1|test)$/,'/:id');
  const html=renderToString(React.createElement(MemoryRouter,{initialEntries:[path]},React.createElement(AppProvider,null,React.createElement(Routes,null,React.createElement(Route,{element:React.createElement(Layout)},React.createElement(Route,{path:routePath,element:React.createElement(Component)}))))));
  if(!html.includes('<main'))throw new Error('Missing layout at '+path);
  console.log('Rendered '+path);
 }
}finally{await server.close()}
