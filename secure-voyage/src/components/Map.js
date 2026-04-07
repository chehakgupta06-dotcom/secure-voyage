import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import './Map.css';

// Fix Leaflet's default icon path issues
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});
// Haversine formula to calculate distance between two lat/lng pairs in km
const calculateDistance = (lat1, lon1, lat2, lon2) => {
  const R = 6371; // Radius of the Earth in km
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a = 
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
    Math.sin(dLon / 2) * Math.sin(dLon / 2);
    
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
};

const Map = () => {
  const navigate = useNavigate();
  const [userLocation, setUserLocation] = useState(null);
  const [locationError, setLocationError] = useState(null);
  const [locations, setLocations] = useState([]);

  const calculateSafety = (location) => {
    return {
      isSafe: (
        location.crimeRate <= 5 && 
        location.recentIncidents <= 5 && 
        (location.possibleAssistance >= 5 || location.pollution<=5)
      ),
      // isSafe: (
      //   location.weather <= 7 &&
      //   location.crimeRate <= 4 &&
      //   location.recentIncidents <= 5 &&
      //   location.possibleAssistance >= 5 &&
      //   location.pollution <= 5
      // ),
      details: {
        weather: location.weather,
        crimeRate: location.crimeRate,
        recentIncidents: location.recentIncidents,
        possibleAssistance: location.possibleAssistance,
        pollution: location.pollution
      }
    };
  };
  // Calculate locations with distances
  const locationsWithDistances = useMemo(() => {
    if (!userLocation) return locations;
    
    return locations.map(location => ({
      ...location,
      distance: calculateDistance(
        userLocation[0],
        userLocation[1],
        location.coordinates.lat,
        location.coordinates.lng

      ).toFixed(1) // Round to 1 decimal place
    }));
  }, [userLocation, locations]);

  useEffect(() => {
    // Check if user is logged in
    const user = localStorage.getItem('user');
    if (!user) {
      navigate('/');
      return;
    }

    // Fetch locations from the backend API using fetch
    const fetchLocations = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/locations');
        const data = await response.json();
        console.log("DATA FROM BACKEND:", data);
        setLocations(data);
      } catch (error) {
        console.error('Error fetching locations:', error);
      }
    };

    fetchLocations();

    // Request location access immediately
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setUserLocation([position.coords.latitude, position.coords.longitude]);
          setLocationError(null);
        },
        (error) => {
          console.error('Error getting location:', error);
          setLocationError('Please enable location access to use this feature.');
        },
        { enableHighAccuracy: true, timeout: 5000 }
      );
    } else {
      setLocationError('Geolocation is not supported by your browser.');
    }
  }, [navigate]);

  return (
    <div className="map-container">
      {locationError && (
        <div className="location-error">
          {locationError}
        </div>
      )}
      <MapContainer
        center={userLocation || [20.5937, 78.9629]} // Default to India's center
        zoom={userLocation ? 15 : 5}
        className="map"
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {userLocation && (
          <Marker position={userLocation}>
            <Popup>
              <strong>Your Location</strong>
            </Popup>
          </Marker>
        )}
        {locationsWithDistances.map(location => {
          const safety = calculateSafety(location);
          const color = safety.isSafe ? 'green' : 'red';
          const customIcon = new L.Icon({
            iconUrl: `https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-${color}.png`,
            shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
            iconSize: [25, 41],
            iconAnchor: [12, 41],
            popupAnchor: [1, -34],
            shadowSize: [41, 41]
          });

          return (
            <Marker 
              key={location.id} 
              position={[location.coordinates.lat, location.coordinates.lng]}
              icon={customIcon}
            >
              <Popup>
                <div className="location-popup">
                  <h3>{location.name}</h3>
                  <p className={safety.isSafe ? 'safe-text' : 'unsafe-text'}>
                    Status: {safety.isSafe ? 'Safe' : 'Exercise Caution'}
                  </p>
                  <div className="safety-details">
                    <p>Weather: {location.weather}/10</p>
                    <p>Crime Rate: {location.crimeRate}/10</p>
                    <p>Recent Incidents: {location.recentIncidents}/10</p>
                    <p>Possible Assistance: {location.possibleAssistance}/10</p>
                    <p>Pollution: {location.pollution}/10</p>
                    <p><strong>Distance:</strong> {location.distance} km</p>

                  </div>
                </div>
              </Popup>
            </Marker>
          );
        })}
      </MapContainer>
    </div>
  );
};

export default Map;

























































// import React, { useState, useEffect } from 'react';
// import { useNavigate } from 'react-router-dom';
// import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
// import 'leaflet/dist/leaflet.css';
// import L from 'leaflet';
// import './Map.css';

// // Fix Leaflet's default icon path issues
// delete L.Icon.Default.prototype._getIconUrl;
// L.Icon.Default.mergeOptions({
//   iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
//   iconUrl: require('leaflet/dist/images/marker-icon.png'),
//   shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
// });

// const Map = () => {
//   const navigate = useNavigate();
//   const [userLocation, setUserLocation] = useState(null);
//   const [locationError, setLocationError] = useState(null);
//   const [locations, setLocations] = useState([
//     // Sample locations - replace with MongoDB data later
//     {
//       id: 1,
//       position: [19.0760, 72.8777], // Mumbai
//       name: 'Mumbai',
//       weather: 6,
//       crimeRate: 3,
//       recentIncidents: 7,
//       possibleAssistance: 8,
//       pollution: 4
//     },
//     {
//       id: 2,
//       position: [28.6139, 77.2090], // Delhi
//       name: 'Delhi',
//       weather: 5,
//       crimeRate: 4,
//       recentIncidents: 6,
//       possibleAssistance: 7,
//       pollution: 5
//     },
//     {
//       id: 3,
//       position: [13.0827, 80.2707], // Chennai
//       name: 'Chennai',
//       weather: 7,
//       crimeRate: 2,
//       recentIncidents: 8,
//       possibleAssistance: 9,
//       pollution: 3
//     }
//   ]);

//   const calculateSafety = (location) => {
//     return {
//       isSafe: (
//         location.weather <= 7 &&
//         location.crimeRate <= 4 &&
//         location.recentIncidents >= 5 &&
//         location.possibleAssistance >= 5 &&
//         location.pollution <= 5
//       ),
//       details: {
//         weather: location.weather,
//         crimeRate: location.crimeRate,
//         recentIncidents: location.recentIncidents,
//         possibleAssistance: location.possibleAssistance,
//         pollution: location.pollution
//       }
//     };
//   };

//   useEffect(() => {
//     // Check if user is logged in
//     const user = localStorage.getItem('user');
//     if (!user) {
//       navigate('/');
//       return;
//     }

//     // Request location access immediately
//     if (navigator.geolocation) {
//       navigator.geolocation.getCurrentPosition(
//         (position) => {
//           setUserLocation([
//             position.coords.latitude,
//             position.coords.longitude
//           ]);
//           setLocationError(null);
//         },
//         (error) => {
//           console.error('Error getting location:', error);
//           setLocationError('Please enable location access to use this feature.');
//         },
//         { enableHighAccuracy: true, timeout: 5000 }
//       );
//     } else {
//       setLocationError('Geolocation is not supported by your browser.');
//     }
//   }, [navigate]);

//   return (
//     <div className="map-container">
//       {locationError && (
//         <div className="location-error">
//           {locationError}
//         </div>
//       )}
//       <MapContainer
//         center={userLocation || [20.5937, 78.9629]} // Default to India's center
//         zoom={userLocation ? 15 : 5}
//         className="map"
//       >
//         <TileLayer
//           attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
//           url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
//         />
//         {userLocation && (
//           <Marker position={userLocation}>
//             <Popup>
//               <strong>Your Location</strong>
//             </Popup>
//           </Marker>
//         )}
//         {locations.map(location => {
//           const safety = calculateSafety(location);
//           const color = safety.isSafe ? 'green' : 'red';
//           const customIcon = new L.Icon({
//             iconUrl: `https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-${color}.png`,
//             shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
//             iconSize: [25, 41],
//             iconAnchor: [12, 41],
//             popupAnchor: [1, -34],
//             shadowSize: [41, 41]
//           });

//           return (
//             <Marker 
//               key={location.id} 
//               position={location.position}
//               icon={customIcon}
//             >
//               <Popup>
//                 <div className="location-popup">
//                   <h3>{location.name}</h3>
//                   <p className={safety.isSafe ? 'safe-text' : 'unsafe-text'}>
//                     Status: {safety.isSafe ? 'Safe' : 'Exercise Caution'}
//                   </p>
//                   <div className="safety-details">
//                     <p>Weather: {location.weather}/10</p>
//                     <p>Crime Rate: {location.crimeRate}/10</p>
//                     <p>Recent Incidents: {location.recentIncidents}/10</p>
//                     <p>Possible Assistance: {location.possibleAssistance}/10</p>
//                     <p>Pollution: {location.pollution}/10</p>
//                   </div>
//                 </div>
//               </Popup>
//             </Marker>
//           );
//         })}
//       </MapContainer>
//     </div>
//   );
// };

// export default Map;
