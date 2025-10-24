import React from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card'

const MemberDistributions: React.FC = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Distributions</h1>
        <p className="text-gray-600">Your interest distributions</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Interest Distributions</CardTitle>
          <CardDescription>
            Your share of credit union profits
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            Distribution history will be displayed here
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default MemberDistributions
