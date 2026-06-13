'use client'

import { useState } from 'react'
import { expertiseApi } from '@/lib/api'
import { MagnifyingGlassIcon } from '@heroicons/react/24/outline'

export default function ExpertisePage() {
  const [keywords, setKeywords] = useState('')
  const [domain, setDomain] = useState('')
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState<any[]>([])
  const [error, setError] = useState('')

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    setResults([])

    const keywordList = keywords.split(',').map(k => k.trim()).filter(k => k)

    try {
      const response = await expertiseApi.discover({
        expertise: keywordList,
        domain: domain || undefined,
        min_confidence: 0.6,
      })
      setResults(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to discover experts')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <div className="flex items-center mb-6">
          <MagnifyingGlassIcon className="h-8 w-8 text-primary-600 mr-3" />
          <h1 className="text-2xl font-bold text-gray-900">Public Expertise Discovery</h1>
        </div>

        <form onSubmit={handleSearch} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Expertise Keywords (comma-separated)
            </label>
            <input
              type="text"
              value={keywords}
              onChange={(e) => setKeywords(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              placeholder="Python, Machine Learning, AI"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Domain (Optional - e.g., conference URL)
            </label>
            <input
              type="text"
              value={domain}
              onChange={(e) => setDomain(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              placeholder="https://conference.example.com/speakers"
            />
          </div>

          <button
            type="submit"
            disabled={loading || !keywords}
            className="w-full bg-primary-600 text-white px-6 py-3 rounded-lg hover:bg-primary-700 disabled:opacity-50"
          >
            {loading ? 'Searching...' : 'Discover Experts'}
          </button>
        </form>

        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            {error}
          </div>
        )}
      </div>

      {results.length > 0 && (
        <div className="space-y-4">
          <h2 className="text-xl font-semibold text-gray-900">
            Found {results.length} experts
          </h2>
          {results.map((profile) => (
            <div key={profile.profile_id} className="bg-white shadow rounded-lg p-6">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">{profile.name}</h3>
                  {profile.title && (
                    <p className="text-gray-600">{profile.title}</p>
                  )}
                  {profile.company && (
                    <p className="text-gray-500 text-sm">{profile.company}</p>
                  )}
                </div>
                <div className="text-right">
                  <div className="text-sm font-medium text-primary-600">
                    {(profile.confidence_score * 100).toFixed(0)}% confidence
                  </div>
                </div>
              </div>

              {profile.expertise && profile.expertise.length > 0 && (
                <div className="mb-4">
                  <div className="flex flex-wrap gap-2">
                    {profile.expertise.map((exp: string, idx: number) => (
                      <span
                        key={idx}
                        className="px-3 py-1 bg-primary-100 text-primary-700 rounded-full text-sm"
                      >
                        {exp}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {profile.contacts && (
                <div className="text-sm text-gray-600 space-y-1">
                  {profile.contacts.github && (
                    <a href={profile.contacts.github} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">
                      GitHub
                    </a>
                  )}
                  {profile.contacts.linkedin && (
                    <a href={profile.contacts.linkedin} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline ml-4">
                      LinkedIn
                    </a>
                  )}
                </div>
              )}

              {profile.sources && profile.sources.length > 0 && (
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <p className="text-xs text-gray-500">
                    Sources: {profile.sources.map((s: any) => s.source_type).join(', ')}
                  </p>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

