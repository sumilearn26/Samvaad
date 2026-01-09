import { useState } from 'react'
import { Route, Switch } from 'wouter'
import Sidebar from './components/Sidebar'
import CandidatesPage from './pages/CandidatesPage'
import CandidateDetailPage from './pages/CandidateDetailPage'
import ScheduledInterviewsPage from './pages/ScheduledInterviewsPage'
import InterviewersPage from './pages/InterviewersPage'

function App() {
  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <main className="flex-1 overflow-auto">
        <Switch>
          <Route path="/" component={CandidatesPage} />
          <Route path="/candidates" component={CandidatesPage} />
          <Route path="/candidates/:id" component={CandidateDetailPage} />
          <Route path="/scheduled" component={ScheduledInterviewsPage} />
          <Route path="/interviewers" component={InterviewersPage} />
        </Switch>
      </main>
    </div>
  )
}

export default App
