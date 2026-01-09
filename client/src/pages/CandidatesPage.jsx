import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'wouter'
import { getCandidates, createCandidate, updateCandidateStatus } from '../lib/api'
import { Plus, Filter, RefreshCw, Search } from 'lucide-react'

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

function CandidatesPage() {
  const queryClient = useQueryClient()
  const [showNewForm, setShowNewForm] = useState(false)
  const [filter, setFilter] = useState('all')
  
  const { data: candidates = [], isLoading, refetch } = useQuery({
    queryKey: ['candidates'],
    queryFn: getCandidates,
    refetchInterval: 5000
  })
  
  const createMutation = useMutation({
    mutationFn: createCandidate,
    onSuccess: () => {
      queryClient.invalidateQueries(['candidates'])
      setShowNewForm(false)
    }
  })
  
  const statusMutation = useMutation({
    mutationFn: ({ id, status }) => updateCandidateStatus(id, status),
    onSuccess: () => {
      queryClient.invalidateQueries(['candidates'])
    }
  })
  
  const handleCreateCandidate = (e) => {
    e.preventDefault()
    const formData = new FormData(e.target)
    createMutation.mutate({
      name: formData.get('name'),
      phone: formData.get('phone'),
      email: formData.get('email'),
      role: formData.get('role') || 'Software Engineer'
    })
  }
  
  const filteredCandidates = filter === 'all' 
    ? candidates 
    : candidates.filter(c => c.status === filter)
  
  const needsScheduling = candidates.filter(c => 
    ['applied', 'shortlisted'].includes(c.status)
  )
  
  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Candidates</h1>
        <p className="text-gray-600">Track and monitor candidates in the hiring pipeline</p>
      </div>
      
      <div className="mb-4 flex flex-wrap gap-2">
        <button 
          onClick={() => setFilter('all')}
          className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
            filter === 'all' ? 'bg-blue-600 text-white' : 'bg-white text-gray-700 border'
          }`}
        >
          All Candidates
        </button>
        <button 
          onClick={() => setFilter('applied')}
          className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
            filter === 'applied' ? 'bg-blue-600 text-white' : 'bg-white text-gray-700 border'
          }`}
        >
          Applied
        </button>
        <button 
          onClick={() => setFilter('scheduled')}
          className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
            filter === 'scheduled' ? 'bg-blue-600 text-white' : 'bg-white text-gray-700 border'
          }`}
        >
          Scheduled
        </button>
        <button 
          onClick={() => setFilter('awaiting_availability')}
          className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
            filter === 'awaiting_availability' ? 'bg-orange-500 text-white' : 'bg-orange-100 text-orange-800 border-orange-200'
          }`}
        >
          Needs Allocation
        </button>
        
        <div className="flex-1" />
        
        <button
          onClick={() => refetch()}
          className="px-3 py-1.5 bg-white border rounded-lg text-sm flex items-center gap-2 hover:bg-gray-50"
        >
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
        
        <button
          onClick={() => setShowNewForm(true)}
          className="px-3 py-1.5 bg-blue-600 text-white rounded-lg text-sm flex items-center gap-2 hover:bg-blue-700"
        >
          <Plus className="w-4 h-4" />
          Add Candidate
        </button>
      </div>
      
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50 border-b">
            <tr>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Task</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Age</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Candidate</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Phone</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Role</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {isLoading ? (
              <tr>
                <td colSpan={7} className="px-4 py-8 text-center text-gray-500">
                  Loading candidates...
                </td>
              </tr>
            ) : filteredCandidates.length === 0 ? (
              <tr>
                <td colSpan={7} className="px-4 py-8 text-center text-gray-500">
                  No candidates found
                </td>
              </tr>
            ) : (
              filteredCandidates.map((candidate) => (
                <tr key={candidate.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3">
                    {['applied', 'shortlisted'].includes(candidate.status) ? (
                      <button
                        onClick={() => statusMutation.mutate({ 
                          id: candidate.id, 
                          status: 'awaiting_availability' 
                        })}
                        className="px-3 py-1 bg-orange-500 text-white text-xs font-medium rounded hover:bg-orange-600"
                      >
                        Schedule
                      </button>
                    ) : (
                      <Link 
                        href={`/candidates/${candidate.id}`}
                        className="px-3 py-1 bg-blue-100 text-blue-700 text-xs font-medium rounded border border-blue-200 hover:bg-blue-200"
                      >
                        View
                      </Link>
                    )}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {candidate.age_display}
                  </td>
                  <td className="px-4 py-3">
                    <Link 
                      href={`/candidates/${candidate.id}`}
                      className="text-blue-600 hover:underline font-medium"
                    >
                      {candidate.name}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {candidate.phone}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {candidate.role}
                  </td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${statusColors[candidate.status]}`}>
                      {statusLabels[candidate.status]}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-1">
                      {candidate.status === 'applied' && (
                        <button
                          onClick={() => statusMutation.mutate({ 
                            id: candidate.id, 
                            status: 'shortlisted' 
                          })}
                          className="px-2 py-1 text-xs bg-blue-50 text-blue-700 rounded hover:bg-blue-100"
                        >
                          Shortlist
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
      
      {showNewForm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <h2 className="text-lg font-semibold mb-4">Add New Candidate</h2>
            <form onSubmit={handleCreateCandidate}>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
                  <input
                    name="name"
                    type="text"
                    required
                    className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="John Doe"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
                  <input
                    name="phone"
                    type="tel"
                    required
                    className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="+1234567890"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                  <input
                    name="email"
                    type="email"
                    required
                    className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="john@example.com"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Role</label>
                  <input
                    name="role"
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="Software Engineer"
                    defaultValue="Software Engineer"
                  />
                </div>
              </div>
              <div className="flex gap-3 mt-6">
                <button
                  type="button"
                  onClick={() => setShowNewForm(false)}
                  className="flex-1 px-4 py-2 border rounded-lg hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createMutation.isPending}
                  className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
                >
                  {createMutation.isPending ? 'Creating...' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

export default CandidatesPage
