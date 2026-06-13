'use client'

import { useState } from 'react'
import { warmIntroApi } from '@/lib/api'
import { UserGroupIcon } from '@heroicons/react/24/outline'

export default function WarmIntroPage() {
  const [targetName, setTargetName] = useState('')
  const [targetCompany, setTargetCompany] = useState('')
  const [purpose, setPurpose] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await warmIntroApi.find({
        target_name: targetName,
        target_company: targetCompany,
        introduction_purpose: purpose,
      })
      setResult(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to find warm introduction path')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="bg-white shadow rounded-lg p-6">
        <div className="flex items-center mb-6">
          <UserGroupIcon className="h-8 w-8 text-primary-600 mr-3" />
          <h1 className="text-2xl font-bold text-gray-900">Warm Introduction Engine</h1>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Target Name
            </label>
            <input
              type="text"
              value={targetName}
              onChange={(e) => setTargetName(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              placeholder="John Doe"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Target Company (Optional)
            </label>
            <input
              type="text"
              value={targetCompany}
              onChange={(e) => setTargetCompany(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              placeholder="Acme Corp"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Introduction Purpose
            </label>
            <select
              value={purpose}
              onChange={(e) => setPurpose(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            >
              <option value="">Select purpose...</option>
              <option value="hire">Hire</option>
              <option value="partner">Partner</option>
              <option value="mentor">Mentor</option>
              <option value="invest">Invest</option>
              <option value="collaborate">Collaborate</option>
              <option value="networking">General Networking</option>
            </select>
          </div>

          <button
            type="submit"
            disabled={loading || !targetName || !purpose}
            className="w-full bg-primary-600 text-white px-6 py-3 rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Finding Path...' : 'Find Warm Introduction Path'}
          </button>
        </form>

        {error && (
          <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            {error}
          </div>
        )}

        {result && (
          <div className="mt-6 space-y-4">
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <h3 className="font-semibold text-green-900 mb-2">
                Found path to {result.target_name}
              </h3>
              <p className="text-sm text-green-700">
                Confidence: {(result.confidence_score * 100).toFixed(0)}%
              </p>
            </div>

            {result.recommended_connector && (
              <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <h3 className="font-semibold text-blue-900 mb-2">
                  Recommended Connector
                </h3>
                <p className="text-blue-700">
                  {result.recommended_connector.name}
                  {result.recommended_connector.title && ` - ${result.recommended_connector.title}`}
                </p>
              </div>
            )}

            {result.suggested_message && (
              <div className="p-4 bg-gray-50 border border-gray-200 rounded-lg">
                <h3 className="font-semibold text-gray-900 mb-2">
                  Suggested Introduction Message
                </h3>
                <p className="text-gray-700 whitespace-pre-wrap">
                  {result.suggested_message}
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

