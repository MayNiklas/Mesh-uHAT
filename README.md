# Mesh-uHAT

A simple E22-900M22S LoRa μHAT for the Raspberry Pi Zero.
Includes a DS3231MZ RTC.

Can be stacked with the Waveshare Ethernet HAT or Ethernet PoE HAT.

## Hardware revisions

- [v3.0.0](https://github.com/MayNiklas/Mesh-uHAT/tree/v3.0.0) uses a surface-mount (SMT) 2x20 GPIO header.
- [v2.0.0](https://github.com/MayNiklas/Mesh-uHAT/tree/v2.0.0) uses a conventional through-hole 2x20 GPIO header.

Both revisions are fully functional and use the same software configuration. Choose whichever header type you prefer for assembly.

### Version 3 assembly

![Mesh-uHAT v3 assembled on a Raspberry Pi Zero 2 W](renders/v3/assembly.png)

### Version 2 assembly

![Mesh-uHAT v2 assembled on a Raspberry Pi Zero 2 W](renders/v2/assembly.png)

## Meshtastic configuration

Enable SPI by adding or enabling the following settings in `/boot/firmware/config.txt` (`/boot/config.txt` on older versions of Raspberry Pi OS).

```ini
dtparam=spi=on
dtoverlay=spi0-0cs
```

See the [Meshtastic Raspberry Pi SPI documentation](https://meshtastic.org/docs/meshtasticd/hardware/boards/raspberry-pi/#spi) for details.

Configure the `Lora` section in `/etc/meshtasticd/config.yaml` as follows.

```yaml
Lora:
  Module: sx1262  # Ebyte E22-900M22S
  CS: 8
  IRQ: 16
  Busy: 20
  Reset: 24
  RXen: 12
  DIO2_AS_RF_SWITCH: true
  DIO3_TCXO_VOLTAGE: true
```

Reboot the Raspberry Pi to apply the SPI settings. If you only change the Meshtastic configuration later, restart the service with `sudo systemctl restart meshtasticd`.

## Real-time clock (RTC)

The DS3231MZ RTC keeps time even when the Raspberry Pi is powered off, provided a backup battery is installed. This allows the Pi to retain an accurate clock without an internet connection.

The HAT has a battery holder for a rechargeable LIR1220 coin cell. It must be charged externally and can keep the RTC running for many years. A non-rechargeable CR1220 coin cell is also suitable.

Enable I²C and the DS3231 device tree overlay by adding or enabling these settings in `/boot/firmware/config.txt` (`/boot/config.txt` on older versions of Raspberry Pi OS).

```ini
dtparam=i2c_arm=on
dtoverlay=i2c-rtc,ds3231
```

Reboot and install the RTC and I²C utilities.

```bash
sudo reboot
```

```bash
sudo apt install i2c-tools util-linux-extra
sudo i2cdetect -y 1
```

The RTC should appear as `UU` at I²C address `0x68`, indicating that the kernel driver has claimed the device. It should also be available as `/dev/rtc0`.

Once the Raspberry Pi's system time is correct (for example, after synchronizing via NTP), initialize the RTC and verify its time.

```bash
sudo hwclock --systohc
sudo hwclock --show
```

On current Raspberry Pi OS releases, the system reads the RTC at boot. To verify this, shut down the Pi, disconnect power, and boot again without a network connection. Check the system time with `date`.

For more information, see the [Raspberry Pi boot configuration documentation](https://www.raspberrypi.com/documentation/computers/config_txt.html) and the [RTC setup guide](https://learn.adafruit.com/adding-a-real-time-clock-to-raspberry-pi/set-rtc-time-2).

## Todo

- [ ] Remove debug pads in the future
