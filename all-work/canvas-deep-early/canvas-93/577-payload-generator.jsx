// file: asin_hhc_gem_dashboard_v1.0/src/components/PayloadGenerator.jsx
import React, { useState } from 'react';
import { Rocket, Sparkles, Image, Globe, FileText, File } from 'lucide-react';
import { Button } from './ui/button'; // shadcn-ui button
import { Input } from './ui/input'; // shadcn-ui input
import { Textarea } from './ui/textarea'; // shadcn-ui textarea
import { generateSha256 } from '../logic/utils';

const PayloadGenerator = () => {
  const [payloadType, setPayloadType] = useState('');
  const [payloadData, setPayloadData] = useState('');
  const [generatedSha, setGeneratedSha] = useState('');
  const [response, setResponse] = useState('');

  const generatePayload = () => {
    if (!payloadType || !payloadData) {
      setResponse('Please select a payload type and enter data.');
      return;
    }

    const timestamp = new Date().toISOString();
    const combinedData = `${payloadType}-${payloadData}-${timestamp}`;
    const sha = generateSha256(combinedData);
    setGeneratedSha(sha);

    // Simulate API call
    setTimeout(() => {
      setResponse(`Payload "${payloadType}" generated with SHA: ${sha.substring(0, 20)}... at ${new Date().toLocaleTimeString()}`);
      setPayloadData('');
      setPayloadType('');
    }, 1000);
  };

  return (
    <div className="dashboard-panel">
      <h2 className="text-xl font-semibold mb-4 text-neonMagenta flex items-center">
        <Rocket className="mr-2" /> Payload Generator (Operator Panel)
      </h2>
      <div className="grid grid-cols-2 gap-4 mb-4">
        <Button
          variant={payloadType === 'H-DIS Proof Bundle' ? 'secondary' : 'outline'}
          onClick={() => setPayloadType('H-DIS Proof Bundle')}
          className="border-gray-700 text-gray-400 hover:text-white hover:border-neonCyan flex items-center justify-center text-sm"
        >
          <FileText className="h-4 w-4 mr-2" /> H-DIS Proof Bundle
        </Button>
        <Button
          variant={payloadType === 'Motion Seal' ? 'secondary' : 'outline'}
          onClick={() => setPayloadType('Motion Seal')}
          className="border-gray-700 text-gray-400 hover:text-white hover:border-neonCyan flex items-center justify-center text-sm"
        >
          <Sparkles className="h-4 w-4 mr-2" /> Motion Seal
        </Button>
        <Button
          variant={payloadType === 'Image Seal' ? 'secondary' : 'outline'}
          onClick={() => setPayloadType('Image Seal')}
          className="border-gray-700 text-gray-400 hover:text-white hover:border-neonCyan flex items-center justify-center text-sm"
        >
          <Image className="h-4 w-4 mr-2" /> Image Seal
        </Button>
        <Button
          variant={payloadType === 'Swarm Payload' ? 'secondary' : 'outline'}
          onClick={() => setPayloadType('Swarm Payload')}
          className="border-gray-700 text-gray-400 hover:text-white hover:border-neonCyan flex items-center justify-center text-sm"
        >
          <Globe className="h-4 w-4 mr-2" /> Swarm Payload
        </Button>
        <Button
          variant={payloadType === 'Codex Export' ? 'secondary' : 'outline'}
          onClick={() => setPayloadType('Codex Export')}
          className="border-gray-700 text-gray-400 hover:text-white hover:border-neonCyan flex items-center justify-center text-sm"
        >
          <File className="h-4 w-4 mr-2" /> Codex Export
        </Button>
        <Button
          variant={payloadType === 'PDF Codex Page' ? 'secondary' : 'outline'}
          onClick={() => setPayloadType('PDF Codex Page')}
          className="border-gray-700 text-gray-400 hover:text-white hover:border-neonCyan flex items-center justify-center text-sm"
        >
          <FileText className="h-4 w-4 mr-2" /> PDF Codex Page
        </Button>
      </div>

      <div className="mb-4">
        <label htmlFor="payloadData" className="block text-sm font-medium text-gray-400 mb-2">Payload Data (JSON/Text)</label>
        <Textarea
          id="payloadData"
          placeholder="Enter payload data here (e.g., {'key': 'value'})"
          value={payloadData}
          onChange={(e) => setPayloadData(e.target.value)}
          className="bg-background border-gray-700 text-white placeholder-gray-500 focus:border-neonGold"
          rows={4}
        />
      </div>

      <Button
        onClick={generatePayload}
        className="w-full bg-neonGold text-black font-bold py-2 rounded-md hover:bg-neonGold/80 transition-colors duration-200"
        disabled={!payloadType || !payloadData}
      >
        Generate {payloadType || 'Payload'}
      </Button>

      {response && (
        <div className="mt-4 p-3 bg-green-900/50 text-green-300 rounded-md border border-green-700 text-sm">
          {response}
          {generatedSha && <p className="text-xs text-gray-400 mt-1">Full SHA: <span className="break-all">{generatedSha}</span></p>}
        </div>
      )}
    </div>
  );
};

export default PayloadGenerator;