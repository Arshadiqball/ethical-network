'use client'

import { useState } from 'react'
import Link from 'next/link'
import { 
  UserGroupIcon, 
  MagnifyingGlassIcon, 
  EnvelopeIcon,
  BuildingStorefrontIcon,
  CalendarIcon
} from '@heroicons/react/24/outline'

const features = [
  {
    name: 'Warm Introductions',
    description: 'Find the best mutual connectors for meaningful introductions',
    icon: UserGroupIcon,
    href: '/warm-intro',
    color: 'bg-blue-500'
  },
  {
    name: 'Expertise Discovery',
    description: 'Discover top professionals from public sources (GitHub, blogs, conferences)',
    icon: MagnifyingGlassIcon,
    href: '/expertise',
    color: 'bg-green-500'
  },
  {
    name: 'Outreach Assistant',
    description: 'Generate personalized, value-driven outreach messages',
    icon: EnvelopeIcon,
    href: '/outreach',
    color: 'bg-purple-500'
  },
  {
    name: 'Network Marketplace',
    description: 'Opt-in professional directory for consent-based networking',
    icon: BuildingStorefrontIcon,
    href: '/marketplace',
    color: 'bg-orange-500'
  },
  {
    name: 'Event Matching',
    description: 'AI-matched networking events and sessions',
    icon: CalendarIcon,
    href: '/events',
    color: 'bg-pink-500'
  },
]

export default function Home() {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <div className="bg-gradient-to-br from-primary-600 to-primary-800 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
          <div className="text-center">
            <h1 className="text-4xl md:text-6xl font-bold mb-6">
              Ethical Network
            </h1>
            <p className="text-xl md:text-2xl mb-8 text-primary-100">
              AI-Powered Professional Networking Platform
            </p>
            <p className="text-lg mb-12 text-primary-200 max-w-3xl mx-auto">
              Grow high-quality professional networks through warm introductions, 
              public expertise discovery, and meaningful connections. 
              Built with ethics, accuracy, and trust at the core.
            </p>
            <div className="flex gap-4 justify-center">
              <Link
                href="/settings"
                className="bg-white text-primary-600 px-8 py-3 rounded-lg font-semibold hover:bg-primary-50 transition"
              >
                Get Started
              </Link>
              <Link
                href="/about"
                className="bg-primary-700 text-white px-8 py-3 rounded-lg font-semibold hover:bg-primary-600 transition border border-primary-500"
              >
                Learn More
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Features Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center mb-16">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Core Modules
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Five powerful modules designed to help you build meaningful professional relationships
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature) => (
            <Link
              key={feature.name}
              href={feature.href}
              className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow border border-gray-200"
            >
              <div className={`${feature.color} w-12 h-12 rounded-lg flex items-center justify-center mb-4`}>
                <feature.icon className="h-6 w-6 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                {feature.name}
              </h3>
              <p className="text-gray-600">
                {feature.description}
              </p>
            </Link>
          ))}
        </div>
      </div>

      {/* Principles Section */}
      <div className="bg-gray-100 py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Our Core Principles
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white p-6 rounded-lg shadow">
              <h3 className="font-semibold text-lg mb-2">No Scraping</h3>
              <p className="text-gray-600">
                Only uses publicly available, consented, or user-provided data
              </p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow">
              <h3 className="font-semibold text-lg mb-2">Source Verification</h3>
              <p className="text-gray-600">
                Every data point has a verified source URL
              </p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow">
              <h3 className="font-semibold text-lg mb-2">Accuracy First</h3>
              <p className="text-gray-600">
                Rejects uncertain data. Quality over quantity.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

