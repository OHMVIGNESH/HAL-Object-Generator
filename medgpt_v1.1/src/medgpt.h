#pragma once

// Include configuration first
#include "medgpt_config.h"

// ===================================================
// ========== Core (Always Included) =================
// ===================================================
#include "Node.h"
#include "NodeManager.h"
#include "ActuatorNode.h"
#include "SensorNode.h"
#include "CommunicationNode.h"
#include "ControllerNode.h"

// ===================================================
// ========== Sensors (Conditional) ==================
// ===================================================
#ifdef MEDGPT_CONTACTLESS_IR_TEMPERATURE_SENSOR
  #include "ContactlessIRTemperatureSensor.h"
#endif

#ifdef MEDGPT_PULSE_OXIMETER_HEART_RATE_MONITOR
  #include "PulseOximeterHeartRateMonitor.h"
#endif

#ifdef MEDGPT_PDM_MEMS_MICROPHONE
  #include "PDMMEMSMicrophone.h"
#endif



// ===================================================
// ========== Actuators (Conditional) ================
// ===================================================


// ===================================================
// ========== Communication (Conditional) ============
// ===================================================


// ===================================================
// ========== Controllers (Conditional) ==============
// ===================================================
