import { useLocation, Link } from 'wouter'
import { 
  Users, 
  Calendar, 
  UserCheck, 
  LayoutDashboard,
  MessageSquare,
  Settings
} from 'lucide-react'

const navItems = [
  { path: '/candidates', icon: Users, label: 'Candidates' },
  { path: '/scheduled', icon: Calendar, label: 'Scheduled Interviews' },
  { path: '/interviewers', icon: UserCheck, label: 'Interviewers' },
]

function Sidebar() {
  const [location] = useLocation()
  
  return (
    <aside className="w-64 bg-slate-800 text-white flex flex-col">
      <div className="p-4 border-b border-slate-700">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-blue-500 rounded flex items-center justify-center">
            <LayoutDashboard className="w-5 h-5" />
          </div>
          <div>
            <h1 className="font-semibold text-sm">Recruiting Portal</h1>
            <p className="text-xs text-slate-400">Interview Scheduler</p>
          </div>
        </div>
      </div>
      
      <nav className="flex-1 p-2">
        {navItems.map((item) => {
          const isActive = location === item.path || 
            (item.path === '/candidates' && location === '/')
          return (
            <Link 
              key={item.path} 
              href={item.path}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-lg mb-1 transition-colors ${
                isActive 
                  ? 'bg-blue-600 text-white' 
                  : 'text-slate-300 hover:bg-slate-700'
              }`}
            >
              <item.icon className="w-5 h-5" />
              <span className="text-sm font-medium">{item.label}</span>
            </Link>
          )
        })}
      </nav>
      
      <div className="p-4 border-t border-slate-700">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-slate-600 rounded-full flex items-center justify-center">
            <span className="text-xs font-medium">RS</span>
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium">Recruiter</p>
            <p className="text-xs text-slate-400">Admin</p>
          </div>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
