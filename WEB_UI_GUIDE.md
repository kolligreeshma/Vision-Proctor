# Vision Proctor - Web UI Guide

## 🌐 Modern Web Dashboard

The Vision Proctor system now includes a **beautiful, modern web-based dashboard** for monitoring exams in real-time!

### ✨ Features

- **Live Video Streaming**: Real-time camera feed in your browser
- **Real-Time Updates**: Instant notifications via WebSocket
- **Student Cards**: Individual monitoring with suspicion scores
- **Violations Timeline**: Live feed of all detected violations
- **Statistics Dashboard**: Total students, attendance, violations, phones
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Modern UI**: Premium design with gradients and animations

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd "d:\BTECH projects\vision-proctor"
.\venv\Scripts\activate
pip install flask flask-socketio
```

### 2. Run the Web Application

```bash
python app.py
```

### 3. Open Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

---

## 📊 Dashboard Features

### Live Video Feed
- Real-time camera stream with overlays
- Face bounding boxes (green = recognized, orange = unknown)
- Mobile phone detection boxes (red)
- FPS counter and duration timer

### Statistics Cards
- **Total Students**: Number of detected students
- **Attendance**: Students marked present
- **Violations**: Total violation count
- **Mobile Phones**: Phones detected

### Student Monitoring
- Individual cards for each student
- Real-time suspicion scores (0-100)
- Color-coded progress bars:
  - 🟢 Green (0-40): Normal behavior
  - 🟡 Orange (40-70): Warning
  - 🔴 Red (70-100): Critical

### Violations Timeline
- Live feed of all violations
- Color-coded by severity
- Timestamps and details
- Auto-scrolling list

### Real-Time Alerts
- Pop-up notifications for critical events
- Mobile phone detection alerts
- Auto-dismiss after 5 seconds

---

## 🎨 UI Design

### Color Scheme
- **Primary**: Purple gradient (#667eea → #764ba2)
- **Success**: Green (#10b981)
- **Warning**: Orange (#f59e0b)
- **Danger**: Red (#ef4444)

### Typography
- **Font**: Inter (Google Fonts)
- **Weights**: 400 (regular), 600 (semibold), 700 (bold)

### Animations
- Smooth transitions
- Pulsing status indicators
- Slide-in alerts
- Hover effects

---

## 🔧 Technical Details

### Backend (Flask)
- **Framework**: Flask 3.1.2
- **Real-Time**: Flask-SocketIO 5.6.0
- **Video Streaming**: MJPEG over HTTP
- **Threading**: Background processing

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with gradients
- **JavaScript**: ES6+ with Socket.IO client
- **Real-Time**: WebSocket communication

### Architecture
```
app.py (Flask Server)
├── Video Streaming Thread
│   ├── Capture frames
│   ├── Process with AI modules
│   └── Encode as JPEG
├── Socket.IO Events
│   ├── stats_update
│   ├── students_update
│   └── new_violation
└── HTTP Routes
    ├── / (Dashboard)
    ├── /video_feed (Stream)
    ├── /generate_report (POST)
    └── /stop_monitoring (POST)
```

---

## 📱 Controls

### Dashboard Buttons

**Generate Report** 📊
- Creates exam integrity report
- Opens in new tab
- Available anytime

**Stop Monitoring** ⏹️
- Stops the monitoring session
- Generates final report
- Redirects to report view

---

## 🌐 Network Access

### Local Access
```
http://localhost:5000
```

### Network Access (Same WiFi)
```
http://<your-ip>:5000
```

Find your IP:
```bash
ipconfig  # Windows
```

---

## 🎯 Comparison: Web UI vs OpenCV Window

| Feature | OpenCV Window | Web Dashboard |
|---------|--------------|---------------|
| **Interface** | Basic overlay | Modern, premium UI |
| **Access** | Local only | Network accessible |
| **Multi-User** | Single viewer | Multiple viewers |
| **Stats** | Limited | Comprehensive |
| **Responsive** | Fixed size | Responsive design |
| **Alerts** | Text only | Visual + animated |
| **Reports** | Terminal | Browser view |

---

## 🔒 Security Notes

- **Local Network Only**: Server binds to 0.0.0.0 for network access
- **No Authentication**: Add authentication for production use
- **HTTP Only**: Use HTTPS in production
- **CORS Enabled**: Allows all origins (restrict in production)

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change port in app.py, line at bottom:
socketio.run(app, host='0.0.0.0', port=5001)  # Use 5001 instead
```

### Video Not Loading
- Check camera permissions
- Ensure camera is not used by another app
- Try different browser (Chrome recommended)

### Real-Time Updates Not Working
- Check browser console for errors
- Ensure Socket.IO connection established
- Refresh the page

### Slow Performance
- Reduce video resolution in config.py
- Lower FPS setting
- Close other applications

---

## 🎓 Demo Tips

1. **Open on Projector**: Show dashboard on big screen
2. **Multiple Browsers**: Open on laptop + phone to show multi-user
3. **Test Scenarios**: Demonstrate all violation types
4. **Show Alerts**: Trigger mobile phone detection for dramatic effect
5. **Generate Report**: Show final report generation

---

## 🚀 Future Enhancements

- [ ] User authentication
- [ ] HTTPS support
- [ ] Export reports as PDF
- [ ] Historical data viewer
- [ ] Email notifications
- [ ] Mobile app
- [ ] Cloud deployment

---

## 📝 Files Structure

```
vision-proctor/
├── app.py                    # Flask web server
├── web/
│   ├── templates/
│   │   └── index.html       # Dashboard HTML
│   └── static/
│       ├── css/
│       │   └── style.css    # Modern styling
│       └── js/
│           └── dashboard.js # Real-time updates
├── modules/                  # AI modules
└── data/                     # Logs and reports
```

---

## ✅ Ready to Use!

Your Vision Proctor system now has a **professional, modern web interface**!

Run `python app.py` and open http://localhost:5000 to see it in action! 🎉
