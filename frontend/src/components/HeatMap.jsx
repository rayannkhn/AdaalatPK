export default function HeatMap() {
  return (
    <div className="bg-surface border border-border rounded-lg p-6">
      <h3 className="font-display text-xl font-bold text-text-primary mb-4">
        Incident Map
      </h3>
      <div className="aspect-video bg-background rounded-lg border border-border flex items-center justify-center">
        <div className="text-center">
          <p className="text-text-secondary text-sm mb-2">
            Interactive Pakistan Map
          </p>
          <p className="text-text-secondary text-xs">
            Cases by district heatmap will render here
          </p>
          <p className="text-text-secondary text-xs mt-1">
            Requires Leaflet.js map integration
          </p>
        </div>
      </div>
      <p className="text-text-secondary text-xs mt-3">
        Heatmap shows concentration of tracked cases across Pakistan's districts.
        Darker areas indicate higher case density.
      </p>
    </div>
  )
}
