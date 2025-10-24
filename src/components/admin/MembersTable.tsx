import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { membersAPI, Member, MemberCreate } from '../../api/members'
import { Button } from '../ui/Button'
import { Input } from '../ui/Input'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card'
import { Plus, Search, Edit, Trash2 } from 'lucide-react'
import toast from 'react-hot-toast'

const MembersTable: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('')
  const [showAddForm, setShowAddForm] = useState(false)
  const [editingMember, setEditingMember] = useState<Member | null>(null)
  const queryClient = useQueryClient()

  const { data: members, isLoading } = useQuery(
    'members',
    () => membersAPI.getMembers({ limit: 100 })
  )

  const createMemberMutation = useMutation(membersAPI.createMember, {
    onSuccess: () => {
      queryClient.invalidateQueries('members')
      setShowAddForm(false)
      toast.success('Member created successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create member')
    }
  })

  const updateMemberMutation = useMutation(
    ({ id, data }: { id: number; data: any }) => membersAPI.updateMember(id, data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('members')
        setEditingMember(null)
        toast.success('Member updated successfully')
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to update member')
      }
    }
  )

  const deleteMemberMutation = useMutation(membersAPI.deleteMember, {
    onSuccess: () => {
      queryClient.invalidateQueries('members')
      toast.success('Member deactivated successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to deactivate member')
    }
  })

  const handleCreateMember = (data: MemberCreate) => {
    createMemberMutation.mutate(data)
  }

  const handleUpdateMember = (id: number, data: any) => {
    updateMemberMutation.mutate({ id, data })
  }

  const handleDeleteMember = (id: number) => {
    if (window.confirm('Are you sure you want to deactivate this member?')) {
      deleteMemberMutation.mutate(id)
    }
  }

  const filteredMembers = members?.filter((member: Member) =>
    member.full_name.toLowerCase().includes(searchTerm.toLowerCase())
  ) || []

  if (isLoading) return <div>Loading...</div>

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Members</h1>
          <p className="text-gray-600">Manage credit union members</p>
        </div>
        <Button onClick={() => setShowAddForm(true)}>
          <Plus className="h-4 w-4 mr-2" />
          Add Member
        </Button>
      </div>

      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle>All Members</CardTitle>
              <CardDescription>
                {filteredMembers.length} members found
              </CardDescription>
            </div>
            <div className="flex items-center space-x-2">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <Input
                  placeholder="Search members..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10 w-64"
                />
              </div>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-3 px-4">Name</th>
                  <th className="text-left py-3 px-4">Joined Date</th>
                  <th className="text-left py-3 px-4">Status</th>
                  <th className="text-left py-3 px-4">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredMembers.map((member: Member) => (
                  <tr key={member.member_id} className="border-b hover:bg-gray-50">
                    <td className="py-3 px-4">
                      <div className="font-medium">{member.full_name}</div>
                    </td>
                    <td className="py-3 px-4 text-gray-600">
                      {new Date(member.joined_date).toLocaleDateString()}
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-1 rounded-full text-xs ${
                        member.is_active 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {member.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex space-x-2">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => setEditingMember(member)}
                        >
                          <Edit className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleDeleteMember(member.member_id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Add Member Modal */}
      {showAddForm && (
        <AddMemberModal
          onClose={() => setShowAddForm(false)}
          onSubmit={handleCreateMember}
          loading={createMemberMutation.isLoading}
        />
      )}

      {/* Edit Member Modal */}
      {editingMember && (
        <EditMemberModal
          member={editingMember}
          onClose={() => setEditingMember(null)}
          onSubmit={(data) => handleUpdateMember(editingMember.member_id, data)}
          loading={updateMemberMutation.isLoading}
        />
      )}
    </div>
  )
}

// Add Member Modal Component
const AddMemberModal: React.FC<{
  onClose: () => void
  onSubmit: (data: MemberCreate) => void
  loading: boolean
}> = ({ onClose, onSubmit, loading }) => {
  const [formData, setFormData] = useState<MemberCreate>({
    full_name: '',
    is_active: true
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit(formData)
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md">
        <h2 className="text-xl font-bold mb-4">Add New Member</h2>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Full Name</label>
            <Input
              value={formData.full_name}
              onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
              required
            />
          </div>
          <div className="flex justify-end space-x-2">
            <Button type="button" variant="outline" onClick={onClose}>
              Cancel
            </Button>
            <Button type="submit" disabled={loading}>
              {loading ? 'Creating...' : 'Create Member'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}

// Edit Member Modal Component
const EditMemberModal: React.FC<{
  member: Member
  onClose: () => void
  onSubmit: (data: Partial<Member>) => void
  loading: boolean
}> = ({ member, onClose, onSubmit, loading }) => {
  const [formData, setFormData] = useState({
    full_name: member.full_name,
    is_active: member.is_active
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit(formData)
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md">
        <h2 className="text-xl font-bold mb-4">Edit Member</h2>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Full Name</label>
            <Input
              value={formData.full_name}
              onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
              required
            />
          </div>
          <div>
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={formData.is_active}
                onChange={(e) => setFormData({ ...formData, is_active: e.target.checked })}
              />
              <span className="text-sm">Active</span>
            </label>
          </div>
          <div className="flex justify-end space-x-2">
            <Button type="button" variant="outline" onClick={onClose}>
              Cancel
            </Button>
            <Button type="submit" disabled={loading}>
              {loading ? 'Updating...' : 'Update Member'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default MembersTable
