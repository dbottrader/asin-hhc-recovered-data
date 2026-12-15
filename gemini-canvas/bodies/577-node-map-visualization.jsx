// file: asin_hhc_gem_dashboard_v1.0/src/components/NodeMapVisualization.jsx
import React, { useState, useEffect, useRef } from 'react';
import { Network } from 'lucide-react';
import * as d3 from 'd3';
import { getNodeMapData } from '../logic/api';

const NodeMapVisualization = () => {
  const svgRef = useRef();
  const [nodeData, setNodeData] = useState({ nodes: [], links: [] });

  useEffect(() => {
    const fetchData = async () => {
      const data = await getNodeMapData();
      setNodeData(data);
    };
    fetchData();
    const interval = setInterval(fetchData, 15000); // Refresh every 15 seconds
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (!nodeData.nodes.length) return;

    const width = svgRef.current.clientWidth;
    const height = svgRef.current.clientHeight;

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove(); // Clear previous render

    const g = svg.append('g');

    const simulation = d3.forceSimulation(nodeData.nodes)
      .force('link', d3.forceLink(nodeData.links).id(d => d.id).distance(100))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .on('tick', ticked);

    const link = g.append('g')
      .attr('stroke', '#999')
      .attr('stroke-opacity', 0.6)
      .selectAll('line')
      .data(nodeData.links)
      .join('line')
      .attr('stroke-width', d => Math.sqrt(d.value || 1))
      .attr('stroke', d => d.health === 'good' ? '#00FFFF' : d.health === 'average' ? '#FFD700' : '#FF00FF'); // Neon colors for link health

    const node = g.append('g')
      .attr('stroke', '#fff')
      .attr('stroke-width', 1.5)
      .selectAll('circle')
      .data(nodeData.nodes)
      .join('circle')
      .attr('r', 8)
      .attr('fill', d => {
        if (d.type === 'you') return '#FF00FF'; // Magenta for 'YOU'
        if (d.type === 'ai') return '#00FFFF';  // Cyan for AI
        if (d.type === 'human') return '#FFD700'; // Gold for Human
        return '#999';
      })
      .call(drag(simulation));

    const labels = g.append('g')
      .attr('class', 'labels')
      .selectAll('text')
      .data(nodeData.nodes)
      .join('text')
      .text(d => d.id)
      .attr('font-size', '10px')
      .attr('fill', d => {
        if (d.type === 'you') return '#FF00FF'; // Magenta for 'YOU'
        if (d.type === 'ai') return '#00FFFF';  // Cyan for AI
        if (d.type === 'human') return '#FFD700'; // Gold for Human
        return '#fff';
      })
      .attr('text-anchor', 'middle')
      .attr('dy', -12)
      .style('pointer-events', 'none'); // So it doesn't interfere with dragging

    node.append('title')
      .text(d => `ID: ${d.id}\nStatus: ${d.status}\nH-DIS Score: ${d.hdisScore}\nLast Interaction: ${new Date(d.lastInteraction).toLocaleString()}`);

    function ticked() {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('cx', d => d.x)
        .attr('cy', d => d.y);

      labels
        .attr('x', d => d.x)
        .attr('y', d => d.y);
    }

    // Zoom functionality
    const zoom = d3.zoom()
      .scaleExtent([0.1, 4])
      .on('zoom', (event) => {
        g.attr('transform', event.transform);
      });
    svg.call(zoom);

  }, [nodeData]);

  const drag = simulation => {
    function dragstarted(event, d) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      d.fx = d.x;
      d.fy = d.y;
    }

    function dragged(event, d) {
      d.fx = event.x;
      d.fy = event.y;
    }

    function dragended(event, d) {
      if (!event.active) simulation.alphaTarget(0);
      d.fx = null;
      d.fy = null;
    }

    return d3.drag()
      .on('start', dragstarted)
      .on('drag', dragged)
      .on('end', dragended);
  };

  return (
    <div className="dashboard-panel">
      <h2 className="text-xl font-semibold mb-4 text-neonGold flex items-center">
        <Network className="mr-2" /> Node Map Visualization
      </h2>
      <div className="relative h-80 bg-card rounded-md border border-gray-700">
        <svg ref={svgRef} className="w-full h-full"></svg>
        <div className="absolute top-2 right-2 p-2 bg-background/70 rounded-md text-xs text-gray-400">
          <p><span className="w-2 h-2 inline-block rounded-full bg-neonMagenta mr-1"></span> YOU</p>
          <p><span className="w-2 h-2 inline-block rounded-full bg-neonCyan mr-1"></span> AI Nodes</p>
          <p><span className="w-2 h-2 inline-block rounded-full bg-neonGold mr-1"></span> Human Nodes</p>
        </div>
      </div>
    </div>
  );
};

export default NodeMapVisualization;