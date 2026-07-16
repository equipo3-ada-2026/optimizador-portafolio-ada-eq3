// Wrapper de Plotly usando la build minificada (plotly.js-dist-min) vía factory.
import createPlotlyComponent from 'react-plotly.js/factory'
// @ts-expect-error — la build dist-min no trae tipos, pero es funcional.
import Plotly from 'plotly.js-dist-min'
import type { Layout, Config, Data } from 'plotly.js'

const PlotlyComp = createPlotlyComponent(Plotly)

const CONFIG_BASE: Partial<Config> = {
  responsive: true,
  displaylogo: false,
  modeBarButtonsToRemove: ['lasso2d', 'select2d'],
}

const LAYOUT_BASE: Partial<Layout> = {
  font: { family: 'Segoe UI, Calibri, sans-serif', color: '#1a1f2b', size: 12 },
  paper_bgcolor: 'white',
  plot_bgcolor: 'white',
  margin: { l: 60, r: 20, t: 40, b: 50 },
  colorway: ['#1F3864', '#800000', '#C5961A', '#2E7D6B', '#6A4C93'],
  hovermode: 'closest',
}

interface Props {
  data: Data[]
  layout?: Partial<Layout>
  height?: number
  style?: React.CSSProperties
}

export default function Plot({ data, layout, height = 380, style }: Props) {
  return (
    <PlotlyComp
      data={data}
      layout={{ ...LAYOUT_BASE, ...layout, autosize: true }}
      config={CONFIG_BASE}
      useResizeHandler
      style={{ width: '100%', height, ...style }}
    />
  )
}
