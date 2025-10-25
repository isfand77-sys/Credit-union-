import React from 'react'
import { NavLink } from 'react-router-dom'
import { 
  Home, 
  Users, 
  CreditCard, 
  DollarSign, 
  TrendingUp, 
  BarChart3,
  Building2,
  X
} from 'lucide-react'
import { cn } from '../../utils/cn'

interface SidebarProps {
  isOpen: boolean
  onClose: () => void
}

const Sidebar: React.FC<SidebarProps> = ({ isOpen, onClose }) => {
  const navItems = [
    { path: '/admin', label: 'Dashboard', icon: Home },
    { path: '/admin/organizations', label: 'Organizations', icon: Building2 },
    { path: '/admin/members', label: 'Members', icon: Users },
    { path: '/admin/loans', label: 'Loans', icon: CreditCard },
    { path: '/admin/payments', label: 'Payments', icon: DollarSign },
    { path: '/admin/distributions', label: 'Distributions', icon: TrendingUp },
    { path: '/admin/reports', label: 'Reports', icon: BarChart3 },
  ]

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div 
          className="fixed inset-0 z-40 bg-black bg-opacity-50 lg:hidden"
          onClick={onClose}
        />
      )}
      
      {/* Sidebar */}
      <div className={cn(
        'fixed inset-y-0 left-0 z-50 w-64 bg-white shadow-lg transform transition-transform duration-300 ease-in-out lg:translate-x-0 lg:static lg:inset-0',
        isOpen ? 'translate-x-0' : '-translate-x-full'
      )}>
        <div className="flex items-center justify-between h-16 px-6 border-b">
          <h1 className="text-xl font-semibold text-gray-900">
            Credit Union
          </h1>
          <button
            onClick={onClose}
            className="lg:hidden p-2 rounded-md text-gray-400 hover:text-gray-600"
          >
            <X className="h-6 w-6" />
          </button>
        </div>
        
        <nav className="mt-6 px-3">
          <div className="space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors',
                      isActive
                        ? 'bg-primary text-primary-foreground'
                        : 'text-gray-700 hover:bg-gray-100 hover:text-gray-900'
                    )
                  }
                  onClick={onClose}
                >
                  <Icon className="mr-3 h-5 w-5" />
                  {item.label}
                </NavLink>
              )
            })}
          </div>
        </nav>
      </div>
    </>
  )
}

export default Sidebar
