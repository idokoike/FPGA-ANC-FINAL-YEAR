# Add SW switches PIO to Audio.qsys

# Load the system
set system_name "Audio"

# Add PIO for SW switches (2 bits input)
add_instance sw_pio altera_avalon_pio 18.1
set_instance_parameter_value sw_pio {direction} {Input}
set_instance_parameter_value sw_pio {width} {2}
set_instance_parameter_value sw_pio {edgeType} {NONE}
set_instance_parameter_value sw_pio {resetValue} {0}

# Connect to clock and reset
add_connection clk_0.clk sw_pio.clk
add_connection clk_0.clk_reset sw_pio.reset

# Connect to Nios II data master
add_connection nios2_gen2_0.data_master sw_pio.s1

# Export external connection
add_interface sw_pio_external_connection conduit end
set_interface_property sw_pio_external_connection EXPORT_OF sw_pio.external_connection

# Set base address (auto-assign)
set_connection_parameter_value nios2_gen2_0.data_master/sw_pio.s1 baseAddress {0x00011080}

# Save the system
save_system
