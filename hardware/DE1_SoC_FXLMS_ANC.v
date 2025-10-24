// ============================================================================
// FXLMS Active Noise Cancellation System for DE1-SoC
// ============================================================================

module DE1_SoC_FXLMS_ANC(

      ///////// CLOCK /////////
      input              CLOCK_50,

      ///////// KEY /////////
      input       [3:0]  KEY,

      ///////// SW /////////
      input       [9:0]  SW,

      ///////// LEDR /////////
      output      [9:0]  LEDR,

      ///////// HEX0-5 /////////
      output      [6:0]  HEX0,
      output      [6:0]  HEX1,
      output      [6:0]  HEX2,
      output      [6:0]  HEX3,
      output      [6:0]  HEX4,
      output      [6:0]  HEX5,

      ///////// AUD /////////
      input              AUD_ADCDAT,
      inout              AUD_ADCLRCK,
      inout              AUD_BCLK,
      output             AUD_DACDAT,
      inout              AUD_DACLRCK,
      output             AUD_XCK,

      ///////// FPGA I2C /////////
      output             FPGA_I2C_SCLK,
      inout              FPGA_I2C_SDAT
);

//=======================================================
//  REG/WIRE declarations
//=======================================================
wire reset_n;

assign reset_n = KEY[0];  // Active low reset

// KEY, SW, LEDR, and HEX are not connected to the Nios II system
assign LEDR = 10'b0;  // All LEDs off
assign HEX0 = 7'h7F;  // 7-segment displays off
assign HEX1 = 7'h7F;
assign HEX2 = 7'h7F;
assign HEX3 = 7'h7F;
assign HEX4 = 7'h7F;
assign HEX5 = 7'h7F;

//=======================================================
//  Structural coding - Audio System instantiation
//=======================================================

Audio u0 (
      .clk_clk                                    (CLOCK_50),           // clk.clk
      .reset_reset_n                              (reset_n),            // reset.reset_n

      .audio_if_conduit_end_XCK                   (AUD_XCK),            // audio_if_conduit_end.XCK
      .audio_if_conduit_end_ADCDAT                (AUD_ADCDAT),         //                     .ADCDAT
      .audio_if_conduit_end_ADCLRC                (AUD_ADCLRCK),        //                     .ADCLRC
      .audio_if_conduit_end_DACDAT                (AUD_DACDAT),         //                     .DACDAT
      .audio_if_conduit_end_DACLRC                (AUD_DACLRCK),        //                     .DACLRC
      .audio_if_conduit_end_BCLK                  (AUD_BCLK),           //                     .BCLK

      .i2c_scl_pio_external_connection_export     (FPGA_I2C_SCLK),      // i2c_scl_pio_external_connection.export
      .i2c_sda_pio_external_connection_export     (FPGA_I2C_SDAT),      // i2c_sda_pio_external_connection.export

      .audio_pll_locked_export                    ()                    // audio_pll_locked.export (not connected)
   );

endmodule
