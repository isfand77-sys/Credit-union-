import React from 'react'
import { useQuery } from 'react-query'
import { useAuth } from '../../contexts/AuthContext'
import { membersAPI } from '../../api/members'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card'
import { DollarSign, TrendingUp, CreditCard, Activity } from 'lucide-react'
import LoadingSpinner from '../ui/LoadingSpinner'

const MemberOverview: React.FC = () => {
  const { user } = useAuth()

  const { data: memberSummary, isLoading } = useQuery(
    ['memberSummary', user?.user_id],
    () => membersAPI.getMemberSummary(user?.user_id || 0),
    {
      enabled: !!user?.user_id
    }
  )

  if (isLoading) return <LoadingSpinner />
  if (!memberSummary) return <div>No data available</div>

  const stats = [
    {
      title: 'Current Balance',
      value: `$${memberSummary.current_balance.toLocaleString()}`,
      icon: DollarSign,
      color: 'text-green-600',
      bgColor: 'bg-green-100'
    },
    {
      title: 'Total Deposits',
      value: `$${memberSummary.total_deposits.toLocaleString()}`,
      icon: TrendingUp,
      color: 'text-blue-600',
      bgColor: 'bg-blue-100'
    },
    {
      title: 'Interest Earned',
      value: `$${memberSummary.total_distributions.toLocaleString()}`,
      icon: Activity,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100'
    },
    {
      title: 'Active Guarantees',
      value: memberSummary.active_guarantees.toString(),
      icon: CreditCard,
      color: 'text-orange-600',
      bgColor: 'bg-orange-100'
    }
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Welcome, {user?.full_name}</h1>
        <p className="text-gray-600">Your credit union overview</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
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
              Your latest transactions
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center space-x-4">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">Interest distribution received</p>
                  <p className="text-xs text-gray-500">2 days ago</p>
                </div>
                <span className="text-sm font-medium text-green-600">+$25.50</span>
              </div>
              <div className="flex items-center space-x-4">
                <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">Deposit made</p>
                  <p className="text-xs text-gray-500">1 week ago</p>
                </div>
                <span className="text-sm font-medium text-blue-600">+$1,000.00</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>
              Common member tasks
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50">
                <div className="font-medium">Make Deposit</div>
                <div className="text-sm text-gray-500">Add funds to your account</div>
              </button>
              <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50">
                <div className="font-medium">View Transactions</div>
                <div className="text-sm text-gray-500">See your transaction history</div>
              </button>
              <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50">
                <div className="font-medium">Check Loans</div>
                <div className="text-sm text-gray-500">View your loan status</div>
              </button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default MemberOverview
