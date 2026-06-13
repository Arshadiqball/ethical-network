'use client'

import { useState, useEffect } from 'react'
import { eventsApi } from '@/lib/api'
import { CalendarIcon } from '@heroicons/react/24/outline'
import { format } from 'date-fns'

export default function EventsPage() {
  const [matches, setMatches] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    loadMatches()
  }, [])

  const loadMatches = async () => {
    setLoading(true)
    setError('')
    try {
      const response = await eventsApi.getMatches(10)
      setMatches(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load event matches')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center">
            <CalendarIcon className="h-8 w-8 text-primary-600 mr-3" />
            <h1 className="text-2xl font-bold text-gray-900">AI-Matched Networking Events</h1>
          </div>
          <button
            onClick={loadMatches}
            className="bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700"
          >
            Refresh Matches
          </button>
        </div>

        <p className="text-gray-600">
          Discover networking events and sessions matched to your expertise and goals.
        </p>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="text-center py-12">
          <div className="text-gray-500">Finding matches...</div>
        </div>
      ) : matches.length === 0 ? (
        <div className="text-center py-12">
          <div className="text-gray-500">No event matches found at this time.</div>
        </div>
      ) : (
        <div className="space-y-6">
          {matches.map((match) => (
            <div key={match.event.id} className="bg-white shadow rounded-lg p-6">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-xl font-semibold text-gray-900">{match.event.name}</h3>
                  {match.event.description && (
                    <p className="text-gray-600 mt-2">{match.event.description}</p>
                  )}
                  <div className="mt-4 flex items-center space-x-4 text-sm text-gray-500">
                    <span>
                      {format(new Date(match.event.start_time), 'MMM d, yyyy h:mm a')}
                    </span>
                    <span className="px-2 py-1 bg-gray-100 rounded">
                      {match.event.event_type}
                    </span>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-2xl font-bold text-primary-600">
                    {match.match_score}%
                  </div>
                  <div className="text-sm text-gray-500">Match Score</div>
                </div>
              </div>

              {match.match_reason && (
                <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                  <p className="text-sm text-blue-700">
                    <span className="font-semibold">Why this match:</span> {match.match_reason}
                  </p>
                </div>
              )}

              {match.icebreaker && (
                <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-lg">
                  <p className="text-sm font-semibold text-green-900 mb-1">Icebreaker:</p>
                  <p className="text-sm text-green-700">{match.icebreaker}</p>
                </div>
              )}

              {match.matched_group && (
                <div className="text-sm text-gray-600">
                  Matched group: {match.matched_group}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

