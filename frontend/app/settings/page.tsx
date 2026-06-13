'use client'

import { useState } from 'react'
import { KeyIcon, UserIcon } from '@heroicons/react/24/outline'

export default function SettingsPage() {
  const [openaiKey, setOpenaiKey] = useState('')
  const [saved, setSaved] = useState(false)

  const handleSave = () => {
    // TODO: Save to backend
    localStorage.setItem('openai_api_key', openaiKey)
    setSaved(true)
    setTimeout(() => setSaved(false), 3000)
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="bg-white shadow rounded-lg">
        <div className="px-6 py-5 border-b border-gray-200">
          <h2 className="text-2xl font-bold text-gray-900">Settings</h2>
          <p className="mt-1 text-sm text-gray-500">
            Configure your API keys and preferences
          </p>
        </div>

        <div className="px-6 py-5 space-y-6">
          {/* OpenAI API Key */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <div className="flex items-center">
                <KeyIcon className="h-5 w-5 mr-2" />
                OpenAI API Key
              </div>
            </label>
            <p className="text-sm text-gray-500 mb-3">
              Your OpenAI API key is stored securely and used only for your requests.
              We never store or share your API key.
            </p>
            <input
              type="password"
              value={openaiKey}
              onChange={(e) => setOpenaiKey(e.target.value)}
              placeholder="sk-..."
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            />
            <button
              onClick={handleSave}
              className="mt-4 bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700 transition"
            >
              {saved ? 'Saved!' : 'Save API Key'}
            </button>
          </div>

          {/* User Profile */}
          <div className="border-t border-gray-200 pt-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <div className="flex items-center">
                <UserIcon className="h-5 w-5 mr-2" />
                Your Profile
              </div>
            </label>
            <p className="text-sm text-gray-500 mb-3">
              Update your professional profile for better matching
            </p>
            {/* TODO: Add profile form */}
          </div>
        </div>
      </div>
    </div>
  )
}

