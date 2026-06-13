'use client'

import { useState, useEffect } from 'react'
import { marketplaceApi } from '@/lib/api'
import { BuildingStorefrontIcon } from '@heroicons/react/24/outline'

export default function MarketplacePage() {
  const [profiles, setProfiles] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    loadProfiles()
  }, [])

  const loadProfiles = async () => {
    setLoading(true)
    setError('')
    try {
      const response = await marketplaceApi.getProfiles({ limit: 20 })
      setProfiles(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load marketplace profiles')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center">
            <BuildingStorefrontIcon className="h-8 w-8 text-primary-600 mr-3" />
            <h1 className="text-2xl font-bold text-gray-900">Opt-In Network Marketplace</h1>
          </div>
          <button
            onClick={loadProfiles}
            className="bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700"
          >
            Refresh
          </button>
        </div>

        <p className="text-gray-600 mb-4">
          Discover professionals who have opted in to be discoverable. All profiles are consent-based.
        </p>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="text-center py-12">
          <div className="text-gray-500">Loading profiles...</div>
        </div>
      ) : profiles.length === 0 ? (
        <div className="text-center py-12">
          <div className="text-gray-500">No opt-in profiles found. Be the first to opt in!</div>
        </div>
      ) : (
        <div className="space-y-4">
          {profiles.map((profile) => (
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
                    Opt-In Profile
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
                <div className="text-sm text-gray-600 space-x-4">
                  {profile.contacts.linkedin && (
                    <a href={profile.contacts.linkedin} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">
                      LinkedIn
                    </a>
                  )}
                  {profile.contacts.github && (
                    <a href={profile.contacts.github} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">
                      GitHub
                    </a>
                  )}
                  {profile.contacts.website && (
                    <a href={profile.contacts.website} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">
                      Website
                    </a>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

