import React from 'react'
import { useQuery } from 'react-query'
import { loansAPI } from '../../api/loans'
import { Button } from '../ui/Button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card'
import { Plus } from 'lucide-react'

const LoansTable: React.FC = () => {

  const { data: loans, isLoading } = useQuery(
    'loans',
    () => loansAPI.getLoans({ limit: 100 })
  )

  if (isLoading) return <div>Loading...</div>

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Loans</h1>
          <p className="text-gray-600">Manage credit union loans</p>
        </div>
        <Button>
          <Plus className="h-4 w-4 mr-2" />
          Add Loan
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>All Loans</CardTitle>
          <CardDescription>
            {loans?.length || 0} loans found
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            Loans management interface will be implemented here
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default LoansTable
