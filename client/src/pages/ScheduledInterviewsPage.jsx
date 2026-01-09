import { useQuery } from '@tanstack/react-query'
import { Link } from 'wouter'
import { getScheduledInterviews } from '../lib/api'
import { Calendar, Clock, User } from 'lucide-react'

function ScheduledInterviewsPage() {
  const { data: interviews = [], isLoading } = useQuery({
    queryKey: ['scheduled-interviews'],
    queryFn: getScheduledInterviews,
    refetchInterval: 5000
  })
  
  const sortedInterviews = [...interviews].sort((a, b) => {
    const dateA = new Date(a.interview.scheduled_time || 0)
    const dateB = new Date(b.interview.scheduled_time || 0)
    return dateA - dateB
  })
  
  const groupedByDate = sortedInterviews.reduce((acc, item) => {
    const date = item.interview.scheduled_time 
      ? new Date(item.interview.scheduled_time).toLocaleDateString('en-US', {
          weekday: 'long',
          year: 'numeric',
          month: 'long',
          day: 'numeric'
        })
      : 'Unscheduled'
    
    if (!acc[date]) acc[date] = []
    acc[date].push(item)
    return acc
  }, {})
  
  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Scheduled Interviews</h1>
        <p className="text-gray-600">View all upcoming interviews organized by date</p>
      </div>
      
      {isLoading ? (
        <div className="animate-pulse space-y-4">
          <div className="h-8 bg-gray-200 rounded w-1/4"></div>
          <div className="h-24 bg-gray-200 rounded"></div>
        </div>
      ) : interviews.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-8 text-center">
          <Calendar className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="font-semibold text-lg mb-2">No Scheduled Interviews</h3>
          <p className="text-gray-600 mb-4">
            Schedule candidates from the Candidates page to see interviews here.
          </p>
          <Link href="/candidates" className="text-blue-600 hover:underline">
            Go to Candidates
          </Link>
        </div>
      ) : (
        <div className="space-y-6">
          {Object.entries(groupedByDate).map(([date, items]) => (
            <div key={date}>
              <h2 className="font-semibold text-lg mb-3 flex items-center gap-2">
                <Calendar className="w-5 h-5 text-blue-600" />
                {date}
              </h2>
              <div className="bg-white rounded-lg shadow divide-y">
                {items.map((item, idx) => (
                  <div key={idx} className="p-4 flex items-center gap-4">
                    <div className="w-16 text-center">
                      <p className="font-semibold text-lg">
                        {item.interview.scheduled_time 
                          ? new Date(item.interview.scheduled_time).toLocaleTimeString('en-US', {
                              hour: 'numeric',
                              minute: '2-digit'
                            })
                          : '--:--'}
                      </p>
                      <p className="text-xs text-gray-500">{item.interview.duration_minutes} min</p>
                    </div>
                    <div className="flex-1">
                      <p className="font-medium">
                        {item.interview.round.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                      </p>
                      <p className="text-sm text-gray-600">
                        <Link href={`/candidates/${item.candidate_id}`} className="text-blue-600 hover:underline">
                          {item.candidate_name}
                        </Link>
                        {' '}&bull;{' '}
                        {item.candidate_phone}
                      </p>
                    </div>
                    <div className="flex items-center gap-2 text-gray-600">
                      <User className="w-4 h-4" />
                      <span className="text-sm">{item.interview.interviewer_name}</span>
                    </div>
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      item.interview.status === 'scheduled'
                        ? 'bg-green-100 text-green-700'
                        : item.interview.status === 'completed'
                        ? 'bg-blue-100 text-blue-700'
                        : 'bg-gray-100 text-gray-700'
                    }`}>
                      {item.interview.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default ScheduledInterviewsPage
