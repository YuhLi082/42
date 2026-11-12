/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   parse.c                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:11:59 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:11:59 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	parse_long(char *s, long *out)
{
	int	i;

	i = 0;
	*out = 0;
	if (!s || s[0] == '\0')
		return (0);
	while (s[i])
	{
		if (s[i] >= '0' && s[i] <= '9')
			*out = *out * 10 + (s[i] - '0');
		else
			return (0);
		i++;
	}
	return (1);
}

static int	set_positive_int(char *s, int *out)
{
	long	val;

	if (!parse_long(s, &val) || val <= 0)
		return (0);
	*out = (int)val;
	return (1);
}

static int	set_non_negative_long(char *s, long *out)
{
	long	val;

	if (!parse_long(s, &val) || val < 0)
		return (0);
	*out = val;
	return (1);
}

int	parse_args(int argc, char **argv, t_cfg *cfg)
{
	if (argc != 9)
		return (0);
	if (!set_positive_int(argv[1], &cfg->number_of_coders))
		return (0);
	if (!set_non_negative_long(argv[2], &cfg->time_to_burnout))
		return (0);
	if (!set_non_negative_long(argv[3], &cfg->time_to_compile))
		return (0);
	if (!set_non_negative_long(argv[4], &cfg->time_to_debug))
		return (0);
	if (!set_non_negative_long(argv[5], &cfg->time_to_refactor))
		return (0);
	if (!set_positive_int(argv[6], &cfg->compiles_required))
		return (0);
	if (!set_non_negative_long(argv[7], &cfg->dongle_cooldown))
		return (0);
	if (strcmp(argv[8], "fifo") == 0)
		cfg->scheduler = POLICY_FIFO;
	else if (strcmp(argv[8], "edf") == 0)
		cfg->scheduler = POLICY_EDF;
	else
		return (0);
	return (1);
}
