	component Audio is
		port (
			audio_if_conduit_end_XCK               : out   std_logic;                                       -- XCK
			audio_if_conduit_end_ADCDAT            : in    std_logic                    := 'X';             -- ADCDAT
			audio_if_conduit_end_ADCLRC            : in    std_logic                    := 'X';             -- ADCLRC
			audio_if_conduit_end_DACDAT            : out   std_logic;                                       -- DACDAT
			audio_if_conduit_end_DACLRC            : in    std_logic                    := 'X';             -- DACLRC
			audio_if_conduit_end_BCLK              : in    std_logic                    := 'X';             -- BCLK
			audio_pll_locked_export                : out   std_logic;                                       -- export
			clk_clk                                : in    std_logic                    := 'X';             -- clk
			i2c_scl_pio_external_connection_export : out   std_logic;                                       -- export
			i2c_sda_pio_external_connection_export : inout std_logic                    := 'X';             -- export
			reset_reset_n                          : in    std_logic                    := 'X';             -- reset_n
			sw_pio_external_connection_export      : in    std_logic_vector(1 downto 0) := (others => 'X')  -- export
		);
	end component Audio;

	u0 : component Audio
		port map (
			audio_if_conduit_end_XCK               => CONNECTED_TO_audio_if_conduit_end_XCK,               --            audio_if_conduit_end.XCK
			audio_if_conduit_end_ADCDAT            => CONNECTED_TO_audio_if_conduit_end_ADCDAT,            --                                .ADCDAT
			audio_if_conduit_end_ADCLRC            => CONNECTED_TO_audio_if_conduit_end_ADCLRC,            --                                .ADCLRC
			audio_if_conduit_end_DACDAT            => CONNECTED_TO_audio_if_conduit_end_DACDAT,            --                                .DACDAT
			audio_if_conduit_end_DACLRC            => CONNECTED_TO_audio_if_conduit_end_DACLRC,            --                                .DACLRC
			audio_if_conduit_end_BCLK              => CONNECTED_TO_audio_if_conduit_end_BCLK,              --                                .BCLK
			audio_pll_locked_export                => CONNECTED_TO_audio_pll_locked_export,                --                audio_pll_locked.export
			clk_clk                                => CONNECTED_TO_clk_clk,                                --                             clk.clk
			i2c_scl_pio_external_connection_export => CONNECTED_TO_i2c_scl_pio_external_connection_export, -- i2c_scl_pio_external_connection.export
			i2c_sda_pio_external_connection_export => CONNECTED_TO_i2c_sda_pio_external_connection_export, -- i2c_sda_pio_external_connection.export
			reset_reset_n                          => CONNECTED_TO_reset_reset_n,                          --                           reset.reset_n
			sw_pio_external_connection_export      => CONNECTED_TO_sw_pio_external_connection_export       --      sw_pio_external_connection.export
		);

