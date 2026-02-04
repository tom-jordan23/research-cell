import { useState, useMemo } from 'react'
import { Link } from 'react-router-dom'
import { useBriefs, useTopics, useSearch } from '../../hooks/useBriefs'
import type { Classification } from '../../types'

function ArchivePage() {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedTopic, setSelectedTopic] = useState<number | null>(null)
  const [selectedClassification, setSelectedClassification] = useState<Classification | null>(null)

  // Fetch data
  const { data: briefs, isLoading: briefsLoading, error: briefsError } = useBriefs({
    topic_id: selectedTopic || undefined,
    classification: selectedClassification || undefined,
  })
  const { data: topics, isLoading: topicsLoading } = useTopics()
  const { data: searchResults, isLoading: searchLoading } = useSearch(searchQuery)

  // Use search results if searching, otherwise use briefs list
  const displayBriefs = useMemo(() => {
    if (searchQuery.length >= 2 && searchResults) {
      return searchResults.results
    }
    return briefs || []
  }, [searchQuery, searchResults, briefs])

  const getClassificationBadge = (classification: string) => {
    const classes: Record<string, string> = {
      flash: 'classification-badge classification-flash',
      priority: 'classification-badge classification-priority',
      'deep-cover': 'classification-badge classification-deep-cover',
    }
    return classes[classification] || classes.flash
  }

  const getTopicName = (topicId: number | null) => {
    if (!topicId || !topics) return null
    const topic = topics.find((t) => t.id === topicId)
    return topic?.name || null
  }

  const isLoading = briefsLoading || topicsLoading || (searchQuery.length >= 2 && searchLoading)

  return (
    <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
      {/* Sidebar - Topics */}
      <div className="lg:col-span-1">
        <div className="terminal-border">
          <div className="terminal-header">
            <span className="text-cell-accent font-bold">TOPICS</span>
          </div>
          <div className="p-4 space-y-2">
            <button
              onClick={() => setSelectedTopic(null)}
              className={`w-full text-left px-3 py-2 rounded text-sm transition-colors ${
                !selectedTopic ? 'bg-cell-accent/20 text-cell-accent' : 'text-gray-400 hover:text-gray-200'
              }`}
            >
              All Topics
              {briefs && (
                <span className="text-gray-600 ml-2">
                  ({briefs.length})
                </span>
              )}
            </button>
            {topicsLoading ? (
              <div className="text-gray-500 text-sm px-3 py-2">Loading topics...</div>
            ) : (
              topics?.map((topic) => (
                <button
                  key={topic.id}
                  onClick={() => setSelectedTopic(topic.id)}
                  className={`w-full text-left px-3 py-2 rounded text-sm transition-colors ${
                    selectedTopic === topic.id ? 'bg-cell-accent/20 text-cell-accent' : 'text-gray-400 hover:text-gray-200'
                  }`}
                >
                  {topic.name}
                  <span className="text-gray-600 ml-2">
                    ({topic.brief_count})
                  </span>
                </button>
              ))
            )}
          </div>

          {/* Classification Filter */}
          <div className="border-t border-cell-accent/30 p-4">
            <div className="text-xs text-gray-500 mb-2">CLASSIFICATION</div>
            <div className="space-y-2">
              <button
                onClick={() => setSelectedClassification(null)}
                className={`w-full text-left px-3 py-1 rounded text-xs ${
                  !selectedClassification ? 'text-cell-accent' : 'text-gray-500 hover:text-gray-300'
                }`}
              >
                All Levels
              </button>
              {(['flash', 'priority', 'deep-cover'] as Classification[]).map((c) => (
                <button
                  key={c}
                  onClick={() => setSelectedClassification(c)}
                  className={`w-full text-left px-3 py-1 rounded text-xs ${
                    selectedClassification === c ? 'text-cell-accent' : 'text-gray-500 hover:text-gray-300'
                  }`}
                >
                  {c.toUpperCase().replace('-', ' ')}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Main content - Briefs */}
      <div className="lg:col-span-3">
        <div className="terminal-border">
          <div className="terminal-header">
            <span className="text-cell-accent font-bold">ARCHIVE</span>
            <div className="flex items-center gap-2">
              <input
                type="text"
                placeholder="Search dossiers..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="input-field text-sm w-64"
              />
              {searchQuery.length >= 2 && searchResults && (
                <span className="text-xs text-gray-500">
                  {searchResults.total} results ({searchResults.search_type})
                </span>
              )}
            </div>
          </div>
          <div className="p-4 space-y-4">
            {isLoading ? (
              <div className="text-center text-gray-500 py-8">
                <div className="animate-pulse">Accessing Archive...</div>
              </div>
            ) : briefsError ? (
              <div className="text-center text-cell-warning py-8">
                <div>Archive access error: {briefsError.message}</div>
                <div className="text-sm text-gray-500 mt-2">
                  Ensure the Command Center is operational.
                </div>
              </div>
            ) : displayBriefs.length === 0 ? (
              <div className="text-center text-gray-500 py-8">
                {searchQuery ? (
                  <>No dossiers found matching "{searchQuery}"</>
                ) : (
                  <>
                    No dossiers in Archive.
                    <div className="text-sm mt-2">
                      Use the Console to initiate research operations.
                    </div>
                  </>
                )}
              </div>
            ) : (
              displayBriefs.map((brief) => (
                <Link
                  key={brief.id}
                  to={`/vault/${brief.id}`}
                  className="block p-4 bg-cell-dark rounded border border-gray-800 hover:border-cell-accent/50 transition-colors"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <span className={getClassificationBadge(brief.classification)}>
                          {brief.classification.replace('-', ' ')}
                        </span>
                        {getTopicName(brief.topic_id) && (
                          <span className="text-xs text-gray-500">
                            {getTopicName(brief.topic_id)}
                          </span>
                        )}
                      </div>
                      <h3 className="text-lg font-semibold text-gray-100 mb-2">
                        {brief.title}
                      </h3>
                      {brief.excerpt && (
                        <p className="text-sm text-gray-400 line-clamp-2">
                          {brief.excerpt}
                        </p>
                      )}
                    </div>
                    <div className="text-xs text-gray-600 whitespace-nowrap">
                      {new Date(brief.created_at).toLocaleDateString()}
                    </div>
                  </div>
                </Link>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default ArchivePage
