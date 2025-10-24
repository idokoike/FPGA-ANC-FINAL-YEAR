
module Audio (
	audio_if_conduit_end_XCK,
	audio_if_conduit_end_ADCDAT,
	audio_if_conduit_end_ADCLRC,
	audio_if_conduit_end_DACDAT,
	audio_if_conduit_end_DACLRC,
	audio_if_conduit_end_BCLK,
	audio_pll_locked_export,
	clk_clk,
	i2c_scl_pio_external_connection_export,
	i2c_sda_pio_external_connection_export,
	reset_reset_n,
	sw_pio_external_connection_export);	

	output		audio_if_conduit_end_XCK;
	input		audio_if_conduit_end_ADCDAT;
	input		audio_if_conduit_end_ADCLRC;
	output		audio_if_conduit_end_DACDAT;
	input		audio_if_conduit_end_DACLRC;
	input		audio_if_conduit_end_BCLK;
	output		audio_pll_locked_export;
	input		clk_clk;
	output		i2c_scl_pio_external_connection_export;
	inout		i2c_sda_pio_external_connection_export;
	input		reset_reset_n;
	input	[1:0]	sw_pio_external_connection_export;
endmodule
