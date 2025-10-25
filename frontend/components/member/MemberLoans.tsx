import React from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card'

const MemberLoans: React.FC = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Loans</h1>
        <p className="text-gray-600">Your loan information</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>My Loans</CardTitle>
          <CardDescription>
            Loans where you are a borrower or guarantor
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            Loan information will be displayed here
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default MemberLoans
