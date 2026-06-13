'use client'

import { useState } from 'react'
import { outreachApi } from '@/lib/api'
import { EnvelopeIcon } from '@heroicons/react/24/outline'

export default function OutreachPage() {
  const [profileId, setProfileId] = useState('')
  const [intent, setIntent] = useState('')
  const [context, setContext] = useState('')
  const [tone, setTone] = useState('professional')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState('')

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await outreachApi.generate({
        target_profile_id: profileId,
        user_intent: intent,
        user_context: context || undefined,
        message_tone: tone,
      })
      setResult(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate outreach message')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="bg-white shadow rounded-lg p-6">
        <div className="flex items-center mb-6">
          <EnvelopeIcon className="h-8 w-8 text-primary-600 mr-3" />
          <h1 className="text-2xl font-bold text-gray-900">Contextual Outreach Assistant</h1>
        </div>

        <form onSubmit={handleGenerate} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Target Profile ID
            </label>
            <input
              type="text"
              value={profileId}
              onChange={(e) => setProfileId(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              placeholder="Enter profile ID from expertise search"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Your Intent
            </label>
            <select
              value={intent}
              onChange={(e) => setIntent(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            >
              <option value="">Select intent...</option>
              <option value="hire">Hire</option>
              <option value="partner">Partner</option>
              <option value="mentor">Mentor</option>
              <option value="invest">Invest</option>
              <option value="collaborate">Collaborate</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Your Context (Optional)
            </label>
            <textarea
              value={context}
              onChange={(e) => setContext(e.target.value)}
              rows={4}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              placeholder="Tell us about yourself, your company, or why you're reaching out..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Message Tone
            </label>
            <select
              value={tone}
              onChange={(e) => setTone(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            >
              <option value="professional">Professional</option>
              <option value="casual">Casual</option>
              <option value="friendly">Friendly</option>
            </select>
          </div>

          <button
            type="submit"
            disabled={loading || !profileId || !intent}
            className="w-full bg-primary-600 text-white px-6 py-3 rounded-lg hover:bg-primary-700 disabled:opacity-50"
          >
            {loading ? 'Generating...' : 'Generate Outreach Message'}
          </button>
        </form>

        {error && (
          <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            {error}
          </div>
        )}

        {result && (
          <div className="mt-6 space-y-4">
            {result.subject_line && (
              <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <h3 className="font-semibold text-blue-900 mb-2">Subject Line</h3>
                <p className="text-blue-700">{result.subject_line}</p>
              </div>
            )}

            <div className="p-4 bg-gray-50 border border-gray-200 rounded-lg">
              <h3 className="font-semibold text-gray-900 mb-2">Personalized Message</h3>
              <p className="text-gray-700 whitespace-pre-wrap">{result.personalized_message}</p>
            </div>

            {result.talking_points && result.talking_points.length > 0 && (
              <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                <h3 className="font-semibold text-green-900 mb-2">Talking Points</h3>
                <ul className="list-disc list-inside text-green-700 space-y-1">
                  {result.talking_points.map((point: string, idx: number) => (
                    <li key={idx}>{point}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.follow_up_suggestion && (
              <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                <h3 className="font-semibold text-yellow-900 mb-2">Follow-up Suggestion</h3>
                <p className="text-yellow-700">{result.follow_up_suggestion}</p>
              </div>
            )}

            <div className="text-sm text-gray-600">
              Recommended contact method: <span className="font-medium">{result.contact_method}</span>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

