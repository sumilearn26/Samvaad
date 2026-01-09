import { useQuery } from '@tanstack/react-query'
import { getInterviewers } from '../lib/api'
import { UserCheck, Calendar, Briefcase } from 'lucide-react'

const roundLabels = {
  recruiter_screen: 'Recruiter Screen',
  technical: 'Technical Interview',
  hiring_manager: 'Hiring Manager'
}

const roundColors = {
  recruiter_screen: 'bg-blue-100 text-blue-700',
  technical: 'bg-purple-100 text-purple-700',
  hiring_manager: 'bg-green-100 text-green-700'
}

function InterviewersPage() {
  const { data: interviewers = [], isLoading } = useQuery({
    queryKey: ['interviewers'],
    queryFn: getInterviewers
  })
  
  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Interviewers</h1>
        <p className="text-gray-600">View interviewer panel and their availability</p>
      </div>
      
      {isLoading ? (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-white rounded-lg shadow p-6 animate-pulse">
              <div className="h-6 bg-gray-200 rounded w-2/3 mb-4"></div>
              <div className="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
              <div className="h-4 bg-gray-200 rounded w-3/4"></div>
            </div>
          ))}
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {interviewers.map((interviewer) => (
            <div key={interviewer.id} className="bg-white rounded-lg shadow p-6">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 bg-slate-200 rounded-full flex items-center justify-center">
                  <UserCheck className="w-6 h-6 text-slate-600" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-lg">{interviewer.name}</h3>
                  <p className="text-gray-600 text-sm flex items-center gap-1">
                    <Briefcase className="w-3 h-3" />
                    {interviewer.role}
                  </p>
                </div>
              </div>
              
              <div className="mt-4">
                <p className="text-xs font-medium text-gray-500 uppercase mb-2">Interview Rounds</p>
                <div className="flex flex-wrap gap-1">
                  {interviewer.rounds.map((round) => (
                    <span 
                      key={round}
                      className={`px-2 py-1 text-xs rounded-full ${roundColors[round] || 'bg-gray-100 text-gray-700'}`}
                    >
                      {roundLabels[round] || round}
                    </span>
                  ))}
                </div>
              </div>
              
              <div className="mt-4">
                <p className="text-xs font-medium text-gray-500 uppercase mb-2 flex items-center gap-1">
                  <Calendar className="w-3 h-3" />
                  Available Slots
                </p>
                <div className="space-y-1">
                  {interviewer.calendar?.slice(0, 3).map((slot, idx) => (
                    <p key={idx} className="text-xs text-gray-600">
                      {new Date(slot.start).toLocaleDateString('en-US', {
                        weekday: 'short',
                        month: 'short',
                        day: 'numeric'
                      })}
                      {': '}
                      {new Date(slot.start).toLocaleTimeString('en-US', {
                        hour: 'numeric',
                        minute: '2-digit'
                      })}
                      {' - '}
                      {new Date(slot.end).toLocaleTimeString('en-US', {
                        hour: 'numeric',
                        minute: '2-digit'
                      })}
                    </p>
                  ))}
                  {(interviewer.calendar?.length || 0) > 3 && (
                    <p className="text-xs text-blue-600">
                      +{interviewer.calendar.length - 3} more slots
                    </p>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default InterviewersPage
