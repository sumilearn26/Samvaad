import { useState } from 'react'
import { useParams, Link } from 'wouter'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { 
  getCandidate, 
  getCandidateMessages, 
  updateCandidateStatus,
  sendMessageToCandidate,
  simulateCandidateResponse,
  getScheduleOptions,
  confirmSchedule
} from '../lib/api'
import { ArrowLeft, Send, MessageCircle, Calendar, Clock, User, Phone, Mail } from 'lucide-react'

const statusColors = {
  applied: 'bg-gray-100 text-gray-800',
  shortlisted: 'bg-blue-100 text-blue-800',
  scheduling: 'bg-yellow-100 text-yellow-800',
  awaiting_availability: 'bg-orange-100 text-orange-800',
  options_sent: 'bg-purple-100 text-purple-800',
  scheduled: 'bg-green-100 text-green-800',
  in_progress: 'bg-indigo-100 text-indigo-800',
  completed: 'bg-emerald-100 text-emerald-800',
  on_hold: 'bg-amber-100 text-amber-800',
  rejected: 'bg-red-100 text-red-800'
}

const statusLabels = {
  applied: 'Applied',
  shortlisted: 'Shortlisted',
  scheduling: 'Scheduling',
  awaiting_availability: 'Awaiting Availability',
  options_sent: 'Options Sent',
  scheduled: 'Scheduled',
  in_progress: 'In Progress',
  completed: 'Completed',
  on_hold: 'On Hold',
  rejected: 'Rejected'
}

function CandidateDetailPage() {
  const { id } = useParams()
  const queryClient = useQueryClient()
  const [message, setMessage] = useState('')
  const [simulatedMessage, setSimulatedMessage] = useState('')
  
  const { data: candidate, isLoading } = useQuery({
    queryKey: ['candidate', id],
    queryFn: () => getCandidate(id),
    refetchInterval: 3000
  })
  
  const { data: messages = [] } = useQuery({
    queryKey: ['messages', id],
    queryFn: () => getCandidateMessages(id),
    refetchInterval: 3000
  })
  
  const { data: scheduleOptions = [] } = useQuery({
    queryKey: ['schedule-options', id],
    queryFn: () => getScheduleOptions(id),
    enabled: !!candidate && ['scheduling', 'options_sent'].includes(candidate.status)
  })
  
  const statusMutation = useMutation({
    mutationFn: ({ status }) => updateCandidateStatus(id, status),
    onSuccess: () => {
      queryClient.invalidateQueries(['candidate', id])
      queryClient.invalidateQueries(['messages', id])
    }
  })
  
  const sendMutation = useMutation({
    mutationFn: (msg) => sendMessageToCandidate(id, msg),
    onSuccess: () => {
      queryClient.invalidateQueries(['messages', id])
      setMessage('')
    }
  })
  
  const simulateMutation = useMutation({
    mutationFn: (msg) => simulateCandidateResponse(id, msg),
    onSuccess: () => {
      queryClient.invalidateQueries(['messages', id])
      queryClient.invalidateQueries(['candidate', id])
      setSimulatedMessage('')
    }
  })
  
  const confirmMutation = useMutation({
    mutationFn: (optionId) => confirmSchedule(id, optionId),
    onSuccess: () => {
      queryClient.invalidateQueries(['candidate', id])
      queryClient.invalidateQueries(['messages', id])
    }
  })
  
  if (isLoading) {
    return (
      <div className="p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="h-4 bg-gray-200 rounded w-1/2"></div>
        </div>
      </div>
    )
  }
  
  if (!candidate) {
    return (
      <div className="p-6">
        <p className="text-red-600">Candidate not found</p>
      </div>
    )
  }
  
  return (
    <div className="p-6">
      <div className="mb-6">
        <Link href="/candidates" className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-4">
          <ArrowLeft className="w-4 h-4" />
          Back to Candidates
        </Link>
        
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{candidate.name}</h1>
            <p className="text-gray-600">{candidate.role}</p>
          </div>
          <span className={`px-3 py-1.5 text-sm font-medium rounded-full ${statusColors[candidate.status]}`}>
            {statusLabels[candidate.status]}
          </span>
        </div>
      </div>
      
      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-2 space-y-6">
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="font-semibold text-lg mb-4 flex items-center gap-2">
              <MessageCircle className="w-5 h-5" />
              WhatsApp Conversation
            </h2>
            
            <div className="h-80 overflow-y-auto bg-gray-50 rounded-lg p-4 mb-4 space-y-3">
              {messages.length === 0 ? (
                <p className="text-center text-gray-500 py-8">
                  No messages yet. Start the scheduling process to begin the conversation.
                </p>
              ) : (
                messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`flex ${msg.direction === 'outbound' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                        msg.direction === 'outbound'
                          ? 'bg-green-500 text-white'
                          : 'bg-white border'
                      }`}
                    >
                      <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                      <p className={`text-xs mt-1 ${
                        msg.direction === 'outbound' ? 'text-green-100' : 'text-gray-400'
                      }`}>
                        {new Date(msg.timestamp).toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                ))
              )}
            </div>
            
            <div className="flex gap-2">
              <input
                type="text"
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Type a message to send..."
                className="flex-1 px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
                onKeyPress={(e) => e.key === 'Enter' && message && sendMutation.mutate(message)}
              />
              <button
                onClick={() => sendMutation.mutate(message)}
                disabled={!message || sendMutation.isPending}
                className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 flex items-center gap-2"
              >
                <Send className="w-4 h-4" />
                Send
              </button>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="font-semibold text-lg mb-4">Simulate Candidate Response</h2>
            <p className="text-sm text-gray-600 mb-3">
              Test the AI by simulating how a candidate might respond via WhatsApp.
            </p>
            <div className="flex gap-2">
              <input
                type="text"
                value={simulatedMessage}
                onChange={(e) => setSimulatedMessage(e.target.value)}
                placeholder="e.g., 'I'm available tomorrow 2-5pm and Friday morning'"
                className="flex-1 px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
                onKeyPress={(e) => e.key === 'Enter' && simulatedMessage && simulateMutation.mutate(simulatedMessage)}
              />
              <button
                onClick={() => simulateMutation.mutate(simulatedMessage)}
                disabled={!simulatedMessage || simulateMutation.isPending}
                className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50"
              >
                {simulateMutation.isPending ? 'Processing...' : 'Simulate'}
              </button>
            </div>
            
            <div className="mt-3 flex flex-wrap gap-2">
              <button
                onClick={() => setSimulatedMessage("I'm available tomorrow from 2pm to 5pm")}
                className="px-2 py-1 text-xs bg-gray-100 rounded hover:bg-gray-200"
              >
                Tomorrow 2-5pm
              </button>
              <button
                onClick={() => setSimulatedMessage("YES")}
                className="px-2 py-1 text-xs bg-gray-100 rounded hover:bg-gray-200"
              >
                YES
              </button>
              <button
                onClick={() => setSimulatedMessage("A")}
                className="px-2 py-1 text-xs bg-gray-100 rounded hover:bg-gray-200"
              >
                Option A
              </button>
              <button
                onClick={() => setSimulatedMessage("B")}
                className="px-2 py-1 text-xs bg-gray-100 rounded hover:bg-gray-200"
              >
                Option B
              </button>
            </div>
          </div>
          
          {candidate.interviews && candidate.interviews.length > 0 && (
            <div className="bg-white rounded-lg shadow p-4">
              <h2 className="font-semibold text-lg mb-4 flex items-center gap-2">
                <Calendar className="w-5 h-5" />
                Scheduled Interviews
              </h2>
              <div className="space-y-3">
                {candidate.interviews.map((interview, idx) => (
                  <div key={interview.id} className="flex items-center gap-4 p-3 bg-gray-50 rounded-lg">
                    <div className="w-8 h-8 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center font-semibold text-sm">
                      {idx + 1}
                    </div>
                    <div className="flex-1">
                      <p className="font-medium">{interview.round.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}</p>
                      <p className="text-sm text-gray-600">
                        with {interview.interviewer_name}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="font-medium">
                        {interview.scheduled_time 
                          ? new Date(interview.scheduled_time).toLocaleDateString('en-US', {
                              weekday: 'short',
                              month: 'short',
                              day: 'numeric'
                            })
                          : 'TBD'}
                      </p>
                      <p className="text-sm text-gray-600">
                        {interview.scheduled_time 
                          ? new Date(interview.scheduled_time).toLocaleTimeString('en-US', {
                              hour: 'numeric',
                              minute: '2-digit'
                            })
                          : ''}
                      </p>
                    </div>
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      interview.status === 'scheduled' 
                        ? 'bg-green-100 text-green-700'
                        : 'bg-gray-100 text-gray-700'
                    }`}>
                      {interview.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
        
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-4">
            <h3 className="font-semibold mb-4">Candidate Info</h3>
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <Phone className="w-4 h-4 text-gray-400" />
                <span className="text-sm">{candidate.phone}</span>
              </div>
              <div className="flex items-center gap-3">
                <Mail className="w-4 h-4 text-gray-400" />
                <span className="text-sm">{candidate.email}</span>
              </div>
              <div className="flex items-center gap-3">
                <Clock className="w-4 h-4 text-gray-400" />
                <span className="text-sm">{candidate.age_display}</span>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-4">
            <h3 className="font-semibold mb-4">Quick Actions</h3>
            <div className="space-y-2">
              {candidate.status === 'applied' && (
                <button
                  onClick={() => statusMutation.mutate({ status: 'shortlisted' })}
                  disabled={statusMutation.isPending}
                  className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 text-sm"
                >
                  Shortlist Candidate
                </button>
              )}
              {['applied', 'shortlisted'].includes(candidate.status) && (
                <button
                  onClick={() => statusMutation.mutate({ status: 'awaiting_availability' })}
                  disabled={statusMutation.isPending}
                  className="w-full px-4 py-2 bg-orange-500 text-white rounded-lg hover:bg-orange-600 disabled:opacity-50 text-sm"
                >
                  Request Availability
                </button>
              )}
              {candidate.status !== 'on_hold' && candidate.status !== 'rejected' && (
                <button
                  onClick={() => statusMutation.mutate({ status: 'on_hold' })}
                  disabled={statusMutation.isPending}
                  className="w-full px-4 py-2 border border-amber-500 text-amber-700 rounded-lg hover:bg-amber-50 disabled:opacity-50 text-sm"
                >
                  Put On Hold
                </button>
              )}
            </div>
          </div>
          
          {scheduleOptions.length > 0 && (
            <div className="bg-white rounded-lg shadow p-4">
              <h3 className="font-semibold mb-4">Schedule Options</h3>
              <div className="space-y-3">
                {scheduleOptions.map((option) => (
                  <div key={option.option_id} className="p-3 border rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold text-blue-600">Option {option.option_id}</span>
                      <button
                        onClick={() => confirmMutation.mutate(option.option_id)}
                        disabled={confirmMutation.isPending}
                        className="px-2 py-1 text-xs bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
                      >
                        Confirm
                      </button>
                    </div>
                    <p className="text-xs text-gray-600 mb-2">{option.rationale}</p>
                    <div className="space-y-1">
                      {option.rounds?.map((round, idx) => (
                        <p key={idx} className="text-xs">
                          {round.round_name}: {new Date(round.start_time).toLocaleDateString()}
                        </p>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default CandidateDetailPage
