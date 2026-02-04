import { useParams, Link } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { useBrief } from '../../hooks/useBriefs'
import { getPdfUrl, getHtmlUrl } from '../../api/client'

function VaultPage() {
  const { briefId } = useParams()
  const { data: brief, isLoading, error } = useBrief(briefId ? parseInt(briefId) : undefined)

  const getClassificationBadge = (classification: string) => {
    const classes: Record<string, string> = {
      flash: 'classification-badge classification-flash',
      priority: 'classification-badge classification-priority',
      'deep-cover': 'classification-badge classification-deep-cover',
    }
    return classes[classification] || classes.flash
  }

  const handleExportPDF = () => {
    if (briefId) {
      window.open(getPdfUrl(parseInt(briefId)), '_blank')
    }
  }

  const handleExportHTML = () => {
    if (briefId) {
      window.open(getHtmlUrl(parseInt(briefId)), '_blank')
    }
  }

  const handleCopy = async () => {
    if (brief?.content) {
      await navigator.clipboard.writeText(brief.content)
      // Could add a toast notification here
    }
  }

  if (isLoading) {
    return (
      <div className="terminal-border">
        <div className="terminal-header">
          <Link to="/archive" className="text-gray-400 hover:text-cell-accent">
            ← ARCHIVE
          </Link>
          <span className="text-cell-accent font-bold">VAULT</span>
        </div>
        <div className="p-8 text-center text-gray-500">
          <div className="animate-pulse">Retrieving dossier from Vault...</div>
        </div>
      </div>
    )
  }

  if (error || !brief) {
    return (
      <div className="terminal-border">
        <div className="terminal-header">
          <Link to="/archive" className="text-gray-400 hover:text-cell-accent">
            ← ARCHIVE
          </Link>
          <span className="text-cell-accent font-bold">VAULT</span>
        </div>
        <div className="p-8 text-center">
          <div className="text-cell-warning mb-2">Dossier not found</div>
          <div className="text-gray-500 text-sm">
            {error?.message || 'The requested dossier does not exist in the Archive.'}
          </div>
          <Link to="/archive" className="btn-primary mt-4 inline-block">
            Return to Archive
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="terminal-border">
      {/* Header */}
      <div className="terminal-header">
        <div className="flex items-center gap-4">
          <Link to="/archive" className="text-gray-400 hover:text-cell-accent">
            ← ARCHIVE
          </Link>
          <span className="text-cell-accent font-bold">VAULT</span>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={handleExportPDF} className="btn-secondary text-sm">
            PDF
          </button>
          <button onClick={handleExportHTML} className="btn-secondary text-sm">
            HTML
          </button>
          <button onClick={handleCopy} className="btn-secondary text-sm">
            COPY
          </button>
        </div>
      </div>

      {/* Metadata */}
      <div className="border-b border-cell-accent/30 p-4 bg-cell-dark/50">
        <div className="flex items-center gap-4 mb-2">
          <span className={getClassificationBadge(brief.classification)}>
            {brief.classification.replace('-', ' ')}
          </span>
          <span className="text-sm text-gray-600">
            {new Date(brief.created_at).toLocaleDateString()}
          </span>
          <span className="text-sm text-gray-600">
            ID: {brief.id}
          </span>
        </div>
        <h1 className="text-2xl font-bold text-gray-100">{brief.title}</h1>
      </div>

      {/* Content */}
      <div className="p-6 max-w-4xl">
        <div className="markdown-content">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {brief.content || ''}
          </ReactMarkdown>
        </div>
      </div>

      {/* Sources Section */}
      {brief.sources && brief.sources.length > 0 && (
        <div className="border-t border-cell-accent/30 p-6 bg-cell-dark/30">
          <h2 className="text-lg font-bold text-cell-accent mb-4">Sources</h2>
          <ol className="space-y-4">
            {brief.sources.map((source, index) => (
              <li key={index} className="text-sm">
                <div className="flex items-start gap-3">
                  <span className="text-cell-accent font-mono">[{index + 1}]</span>
                  <div>
                    <div className="font-semibold text-gray-200">{source.title}</div>
                    <div className="text-xs text-gray-500 mt-1">
                      <span className="uppercase">{source.type}</span>
                    </div>
                    {source.scope && (
                      <div className="text-gray-400 mt-1">{source.scope}</div>
                    )}
                    {source.url && (
                      <a
                        href={source.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-cell-accent hover:underline mt-1 block truncate"
                      >
                        {source.url}
                      </a>
                    )}
                  </div>
                </div>
              </li>
            ))}
          </ol>
        </div>
      )}

      {/* Verification Section */}
      {brief.verification && (
        <div className="border-t border-cell-accent/30 p-6 bg-cell-dark/50">
          <h2 className="text-lg font-bold text-cell-accent mb-4">VERIFIER Report</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
            <div className="text-center p-3 bg-cell-dark rounded">
              <div className="text-2xl font-bold text-cell-accent">
                {brief.verification.claims_checked}
              </div>
              <div className="text-xs text-gray-500">Claims Checked</div>
            </div>
            <div className="text-center p-3 bg-cell-dark rounded">
              <div className="text-2xl font-bold text-green-500">
                {brief.verification.claims_verified}
              </div>
              <div className="text-xs text-gray-500">Verified</div>
            </div>
            <div className="text-center p-3 bg-cell-dark rounded">
              <div className="text-2xl font-bold text-cell-warning">
                {brief.verification.claims_unverified}
              </div>
              <div className="text-xs text-gray-500">Unverified</div>
            </div>
            <div className="text-center p-3 bg-cell-dark rounded">
              <div className="text-sm font-bold text-gray-300 uppercase">
                {brief.verification.status}
              </div>
              <div className="text-xs text-gray-500">Status</div>
            </div>
          </div>
          {brief.verification.verifier_notes && (
            <div className="text-sm text-gray-400 border-l-2 border-cell-accent/50 pl-4">
              <span className="text-xs text-gray-500 block mb-1">VERIFIER Notes:</span>
              {brief.verification.verifier_notes}
            </div>
          )}
        </div>
      )}

      {/* Footer */}
      <div className="border-t border-cell-accent/30 p-4 text-xs text-gray-600 text-center">
        Generated by Research Cell • Dossier ID: {brief.id}
      </div>
    </div>
  )
}

export default VaultPage
