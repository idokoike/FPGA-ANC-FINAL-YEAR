	Audio u0 (
		.audio_if_conduit_end_XCK               (<connected-to-audio_if_conduit_end_XCK>),               //            audio_if_conduit_end.XCK
		.audio_if_conduit_end_ADCDAT            (<connected-to-audio_if_conduit_end_ADCDAT>),            //                                .ADCDAT
		.audio_if_conduit_end_ADCLRC            (<connected-to-audio_if_conduit_end_ADCLRC>),            //                                .ADCLRC
		.audio_if_conduit_end_DACDAT            (<connected-to-audio_if_conduit_end_DACDAT>),            //                                .DACDAT
		.audio_if_conduit_end_DACLRC            (<connected-to-audio_if_conduit_end_DACLRC>),            //                                .DACLRC
		.audio_if_conduit_end_BCLK              (<connected-to-audio_if_conduit_end_BCLK>),              //                                .BCLK
		.audio_pll_locked_export                (<connected-to-audio_pll_locked_export>),                //                audio_pll_locked.export
		.clk_clk                                (<connected-to-clk_clk>),                                //                             clk.clk
		.i2c_scl_pio_external_connection_export (<connected-to-i2c_scl_pio_external_connection_export>), // i2c_scl_pio_external_connection.export
		.i2c_sda_pio_external_connection_export (<connected-to-i2c_sda_pio_external_connection_export>), // i2c_sda_pio_external_connection.export
		.reset_reset_n                          (<connected-to-reset_reset_n>),                          //                           reset.reset_n
		.sw_pio_external_connection_export      (<connected-to-sw_pio_external_connection_export>)       //      sw_pio_external_connection.export
	);

