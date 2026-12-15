// file: asin_hhc_gem_dashboard_v1.0/src/components/PLPParticipationScoring.jsx
import React, { useState, useEffect } from 'react';
import { Award } from 'lucide-react';
import { getPLPHistory } from '../logic/api';
import { generateSha256 } from '../logic/utils';

const PLPParticipationScoring = () => {
  const [plpHistory, setPlpHistory] = useState([]);
  const [currentDate] = useState(new Date());

  useEffect(() => {
    const fetchData = async () => {
      const data = await getPLPHistory();
      setPlpHistory(data);
    };
    fetchData();
    const interval = setInterval(fetchData, 60000 * 5); // Refresh every 5 minutes
    return () => clearInterval(interval);
  }, []);

  const getDayStatus = (day) => {
    const dayData = plpHistory.find(item => new Date(item.date).toDateString() === day.toDateString());
    return dayData ? (dayData.verified ? 'verified' : 'unverified') : 'missed';
  };

  const getDaysInMonth = (year, month) => {
    return new Date(year, month + 1, 0).getDate();
  };

  const currentMonthDays = Array.from({ length: getDaysInMonth(currentDate.getFullYear(), currentDate.getMonth()) }, (_, i) => {
    const day = new Date(currentDate.getFullYear(), currentDate.getMonth(), i + 1);
    return {
      date: day,
      status: getDayStatus(day),
      sha: generateSha256(day.toDateString()), // Simulated SHA for the day
    };
  });

  const totalVerified = currentMonthDays.filter(day => day.status === 'verified').length;
  const totalDays = currentMonthDays.length;

  return (
    <div className="dashboard-panel">
      <h2 className="text-xl font-semibold mb-4 text-neonMagenta flex items-center">
        <Award className="mr-2" /> PLP / Participation Scoring For Users
      </h2>
      <div className="mb-4">
        <p className="text-gray-400 text-sm">Monthly Participation Overview:</p>
        <p className="text-2xl font-bold text-neonGold">{totalVerified} / {totalDays} Days Verified</p>
        <p className="text-gray-500 text-xs">Future HHC token rewards based on verified days.</p>
      </div>
      <div className="grid grid-cols-7 gap-2">
        {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(dayName => (
          <div key={dayName} className="text-center text-gray-500 text-xs">{dayName}</div>
        ))}
        {Array.from({ length: new Date(currentDate.getFullYear(), currentDate.getMonth(), 1).getDay() }, (_, i) => (
          <div key={`empty-${i}`} className="h-8 w-8"></div>
        ))}
        {currentMonthDays.map((day, index) => (
          <div
            key={index}
            className={`h-8 w-8 flex items-center justify-center rounded-sm text-sm font-bold
              ${day.status === 'verified' ? 'bg-green-700/50 border border-green-500 text-green-300 shadow-neon-cyan' : ''}
              ${day.status === 'unverified' ? 'bg-yellow-700/50 border border-yellow-500 text-yellow-300' : ''}
              ${day.status === 'missed' ? 'bg-gray-800 border border-gray-700 text-gray-500' : ''}
            `}
            title={`Day: ${day.date.toLocaleDateString()} | Status: ${day.status} | SHA: ${day.sha.substring(0, 15)}...`}
          >
            {day.date.getDate()}
          </div>
        ))}
      </div>
    </div>
  );
};

export default PLPParticipationScoring;