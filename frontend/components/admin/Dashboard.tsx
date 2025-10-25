import React from 'react'
import { useQuery } from 'react-query'
import { reportsAPI } from '../../api/reports'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card'
import { 
  Users, 
  CreditCard, 
  DollarSign, 
  TrendingUp,
  Activity,
  AlertCircle
} from 'lucide-react'
import LoadingSpinner from '../ui/LoadingSpinner'

const Dashboard: React.FC = () => {
  const { data: summary, isLoading, error } = useQuery(
    'creditUnionSummary',
    reportsAPI.getCreditUnionSummary
  )

  if (isLoading) return <LoadingSpinner />
  if (error) return <div className="text-red-500">Error loading dashboard data</div>

  const stats = [
    {
      title: 'Total Members',
      value: summary?.total_members || 0,
      icon: Users,
      color: 'text-blue-600',
      bgColor: 'bg-blue-100'
    },
    {
      title: 'Active Members',
      value: summary?.active_members || 0,
      icon: Activity,
      color: 'text-green-600',
      bgColor: 'bg-green-100'
    },
    {
      title: 'Total Balance',
      value: `$${(summary?.total_balance || 0).toLocaleString()}`,
      icon: DollarSign,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100'
    },
    {
      title: 'Active Loans',
      value: summary?.active_loans || 0,
      icon: CreditCard,
      color: 'text-orange-600',
      bgColor: 'bg-orange-100'
    },
    {
      title: 'Total Loan Amount',
      value: `$${(summary?.total_loan_amount || 0).toLocaleString()}`,
      icon: TrendingUp,
      color: 'text-indigo-600',
      bgColor: 'bg-indigo-100'
    },
    {
      title: 'Interest Distributed',
      value: `$${(summary?.total_interest_distributed || 0).toLocaleString()}`,
      icon: AlertCircle,
      color: 'text-pink-600',
      bgColor: 'bg-pink-100'
    }
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Overview of your credit union</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {stats.map((stat, index) => {
          const Icon = stat.icon
          return (
            <Card key={index}>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">
                  {stat.title}
                </CardTitle>
                <div className={`p-2 rounded-full ${stat.bgColor}`}>
                  <Icon className={`h-4 w-4 ${stat.color}`} />
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stat.value}</div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
            <CardDescription>
              Latest transactions and updates
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center space-x-4">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">New member registered</p>
                  <p className="text-xs text-gray-500">2 minutes ago</p>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">Loan payment received</p>
                  <p className="text-xs text-gray-500">1 hour ago</p>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">Interest distributed</p>
                  <p className="text-xs text-gray-500">1 day ago</p>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>
              Common administrative tasks
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50">
                <div className="font-medium">Add New Member</div>
                <div className="text-sm text-gray-500">Register a new credit union member</div>
              </button>
              <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50">
                <div className="font-medium">Create Loan</div>
                <div className="text-sm text-gray-500">Issue a new loan to a member</div>
              </button>
              <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50">
                <div className="font-medium">Record Payment</div>
                <div className="text-sm text-gray-500">Log a loan payment</div>
              </button>
              <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50">
                <div className="font-medium">Generate Report</div>
                <div className="text-sm text-gray-500">View financial reports</div>
              </button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default Dashboard
