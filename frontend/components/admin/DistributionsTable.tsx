import React from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card'

const DistributionsTable: React.FC = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Distributions</h1>
        <p className="text-gray-600">Manage interest distributions</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>All Distributions</CardTitle>
          <CardDescription>
            Interest distribution management interface
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            Distributions management interface will be implemented here
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default DistributionsTable
