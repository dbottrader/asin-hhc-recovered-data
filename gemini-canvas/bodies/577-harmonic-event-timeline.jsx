// file: asin_hhc_gem_dashboard_v1.0/src/components/HarmonicEventTimeline.jsx
import React, { useState, useEffect } from 'react';
import { History } from 'lucide-react';
import { getEventLog } from '../logic/api';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from './ui/dialog'; // shadcn-ui dialog

const HarmonicEventTimeline = () => {
  const [events, setEvents] = useState([]);
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      const data = await getEventLog();
      // Sort events by timestamp for timeline display
      setEvents(data.sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp)));
    };
    fetchData();
    const interval = setInterval(fetchData, 60000); // Refresh every minute
    return () => clearInterval(interval);
  }, []);

  const handleDotClick = (event) => {
    setSelectedEvent(event);
    setIsModalOpen(true);
  };

  const groupEventsByDay = (eventList) => {
    const grouped = {};
    eventList.forEach(event => {
      const date = new Date(event.timestamp).toDateString();
      if (!grouped[date]) {
        grouped[date] = [];
      }
      grouped[date].push(event);
    });
    return Object.entries(grouped).sort((a, b) => new Date(a[0]) - new Date(b[0]));
  };

  const groupedEvents = groupEventsByDay(events);

  return (
    <div className="dashboard-panel">
      <h2 className="text-xl font-semibold mb-4 text-neonCyan flex items-center">
        <History className="mr-2" /> Harmonic Event Timeline
      </h2>
      <div className="h-80 overflow-y-auto relative py-4">
        {groupedEvents.map(([date, dailyEvents], dayIndex) => (
          <div key={date} className="relative mb-8">
            <h3 className="text-sm font-semibold text-gray-400 sticky top-0 bg-dashboardBg z-10 py-1 -mx-4 px-4 border-b border-gray-700">
              {new Date(date).toLocaleDateString()}
            </h3>
            <div className="flex flex-col space-y-4 pt-4 pl-4 border-l-2 border-gray-700 ml-2">
              {dailyEvents.map((event, eventIndex) => (
                <div
                  key={eventIndex}
                  className="relative flex items-center cursor-pointer group"
                  onClick={() => handleDotClick(event)}
                >
                  <div className="absolute -left-5 w-3 h-3 rounded-full bg-neonGold border-2 border-neonGold z-10 group-hover:scale-125 transition-transform duration-200"></div>
                  <div className="ml-2 bg-card p-2 rounded-md shadow-sm border border-gray-800 flex-1 hover:border-neonGold transition-all duration-200">
                    <p className="text-xs text-gray-500">{new Date(event.timestamp).toLocaleTimeString()}</p>
                    <p className="text-gray-300 text-sm font-medium">{event.title}</p>
                    <p className="text-gray-400 text-xs">{event.description.substring(0, 70)}...</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {selectedEvent && (
        <Dialog open={isModalOpen} onOpenChange={setIsModalOpen}>
          <DialogContent className="sm:max-w-[425px] bg-card border-neonMagenta">
            <DialogHeader>
              <DialogTitle className="text-neonMagenta">{selectedEvent.title}</DialogTitle>
              <DialogDescription className="text-gray-400">
                Timestamp: {new Date(selectedEvent.timestamp).toLocaleString()}
              </DialogDescription>
            </DialogHeader>
            <div className="py-4 text-gray-300">
              <p className="mb-2">{selectedEvent.description}</p>
              <p className="text-sm">
                <span className="font-semibold text-neonGold">Event Type:</span> {selectedEvent.type}
              </p>
              <p className="text-sm">
                <span className="font-semibold text-neonGold">SHA-Stamp:</span> <span className="break-all text-xs">{selectedEvent.sha}</span>
              </p>
              {selectedEvent.details && (
                <div className="mt-4">
                  <p className="font-semibold text-neonGold">Details:</p>
                  <pre className="bg-background p-2 rounded-md text-xs overflow-x-auto text-gray-400">
                    {JSON.stringify(selectedEvent.details, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          </DialogContent>
        </Dialog>
      )}
    </div>
  );
};

export default HarmonicEventTimeline;